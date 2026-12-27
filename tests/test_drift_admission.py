"""Drift admission uses complete Git inputs and attributes extraction gaps."""

import hashlib
import json
import os
import re
import subprocess
from contextlib import nullcontext
from dataclasses import replace
from itertools import repeat
from pathlib import Path
from types import SimpleNamespace

import pytest

from llm_wiki_cli.extractors import common, native_diagnostics
from llm_wiki_cli.services import drift_admission
from llm_wiki_cli.services import drift_snapshots as drift
from llm_wiki_cli.services import helper_cache
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_reachability import discover_flow_impact
from llm_wiki_cli.services.drift_report import build_drift_report
from llm_wiki_engine import source_selection as selection
from llm_wiki_engine.host import Host, using_host
from llm_wiki_engine.path_policy import EXCLUDED_DIRS
from tests.test_change_selection import git
from tests.test_drift_evidence import _inputs_with_plan
from tests.test_drift_report import _example
from tests.test_drift_snapshots import _PreparedHost, _prepared_handles, _protect, _selection
from tests.test_exact_change_ranges import _commit, _write
from tests.test_helper_cache import _native_build, _profile


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    return root


def _capture(repo, **kwargs):
    selected = select_diff_range(repo, "HEAD~..HEAD")
    return drift.open_drift_snapshots(repo, selected, policy_sha=selected.base_sha, **kwargs)


@pytest.mark.parametrize("field", ["include", "exclude", "config", "path"])
def test_selection_exact_and_one_over(tmp_path, field):
    _write(tmp_path, "app/model.py", "class User: pass")
    control = selection.SOURCE_SELECTION_PATH
    for extra in (0, 1):
        if field == "config":
            raw = _selection("app").ljust(65536 + extra)
            failure = "source_selection.*65536 bytes"
        elif field == "path":
            name = "é" * 512 + "a" * extra
            assert len(name.encode()) == 1024 + extra
            raw = _selection("app", name)
            failure = r"include\[1\].*1024 UTF-8 bytes"
        else:
            paths = [f"app/z{i}" for i in range(512 + extra)]
            raw = (_selection("app/model.py", *paths[1:]) if field == "include" else
                   json.dumps(dict(json.loads(_selection("app")), exclude=paths)))
            failure = f"{field}.*512 paths"
        _write(tmp_path, control, raw)
        if extra:
            with pytest.raises(drift.DriftSnapshotError, match=failure + ".*review"):
                with drift._checked_inputs():
                    drift.build_source_snapshot(tmp_path)
        else:
            assert drift.build_source_snapshot(tmp_path).all_source_paths == ("app/model.py",)


def test_validation_scan_exact_and_one_over(tmp_path, monkeypatch):
    # Exercise the actual bound without allocating 100,001 physical files.
    for count in (100_000, 100_001):
        entries = repeat(SimpleNamespace(name="entry"), count)
        monkeypatch.setattr(selection.os, "scandir", lambda _: nullcontext(entries))
        with (pytest.raises(drift.DriftSnapshotError, match="include.*100000 entries.*review")
              if count > 100_000 else nullcontext()):
            with drift._checked_inputs():
                result = selection._bounded_directory_entries(
                    tmp_path, selected_root="app", remaining=selection._MAX_SELECTION_SCAN_ENTRIES,
                )
                assert len(result) == 100_000


def test_rejected_accepted_policy_cannot_be_hidden_by_proposed_policy(repo):
    _write(repo, "app/main.py", "pass")
    _write(repo, selection.SOURCE_SELECTION_PATH, _selection("app").ljust(65537))
    policy = _commit(repo, "invalid target")
    _write(repo, selection.SOURCE_SELECTION_PATH, _selection("app"))
    _commit(repo, "base")
    _write(repo, "app/main.py", "print(1)")
    _commit(repo, "head")
    with pytest.raises(drift.DriftSnapshotError, match="source_selection.*65536 bytes.*review"):
        with drift.open_drift_snapshots(
            repo, select_diff_range(repo, "HEAD~..HEAD"), policy_sha=policy, allow_partial=True,
        ):
            pytest.fail("A failed scope validation cannot support a partial comparison")


def test_complete_endpoint_admission_includes_unselected_files(repo, monkeypatch):
    _write(repo, "main.py", "pass")
    _write(repo, "notes.txt", "a" * 512)
    _commit(repo, "base")
    _write(repo, "main.py", "pass\n")
    _commit(repo, "head")
    monkeypatch.setattr(drift, "_MAX_ENTRIES", 2)
    monkeypatch.setattr(drift, "_MAX_OBJECT_BYTES", 512)
    with _capture(repo) as pair:
        assert pair.head.accepted.admission.complete
    for key, value, reason in [
        ("_MAX_ENTRIES", 1, "entry budget of 1"),
        ("_MAX_OBJECT_BYTES", 511, "object byte budget of 511"),
        ("_MAX_BYTES", 512, "byte budget of 512"),
    ]:
        with monkeypatch.context() as limits:
            limits.setattr(drift, key, value)
            with pytest.raises(drift.DriftSnapshotError, match=reason):
                with _capture(repo, allow_partial=True):
                    pytest.fail("Cannot compare truncated trees")


def test_required_openapi_exact_over_and_absent(repo):
    spec = "spec/api.json"
    _write(repo, "app.py", "pass")
    _write(repo, spec, "{}".ljust(16 << 20))
    _commit(repo, "base")
    _write(repo, spec, "{}".ljust((16 << 20) + 1))
    _commit(repo, "head")
    with _capture(repo, required_specs=(spec, "missing.json"), allow_partial=True) as pair:
        assert pair.base.specs[spec].complete
        assert not pair.head.specs[spec].complete
        assert pair.head.specs[spec].reason == "OpenAPI input is 16777217 bytes, limit 16777216 bytes"
        for endpoint in (pair.base, pair.head):
            assert endpoint.specs["missing.json"].state == "unavailable"
            assert endpoint.specs["missing.json"].recovery
            assert endpoint.accepted.admission.complete
            assert set(endpoint.accepted.inventory.inventory) == {"app.py"}
    with pytest.raises(drift.DriftSnapshotError, match="16777217.*16777216"):
        with _capture(repo, required_specs=(spec,)):
            pytest.fail("The default consumer requires complete captures")


def test_missing_helper_unsupported_and_parse_gaps_stay_scoped(repo, monkeypatch):
    _write(repo, "good.py", "class Good: pass")
    _write(repo, "bad.py", "class Before: pass")
    _commit(repo, "base")
    _write(repo, "bad.py", "def (")
    _write(repo, "A.java", "class A {}")
    _write(repo, "mod.rs", "pub fn f() {}")
    _write(repo, "app.js", "export function example() {}")
    _write(repo, "x,y.ts", "export const x = 1")
    _commit(repo, "head")
    _protect(monkeypatch)
    with _capture(repo, allow_partial=True) as pair:
        assert pair.base.accepted.admission.complete
        empty = pair.base.accepted.admission
        request, = empty.collectors(scope="base", languages=["rust"])
        row, = empty.evidence("flow", scope="base", languages=["rust"])
        assert row["source"] == request.source and row["status"] == "complete"
        assert row["observed"] == row["emitted"] == 0
        source = pair.head.accepted
        admission = source.admission
        assert not admission.complete and source.inventory.failed
        assert set(source.inventory.inventory) == {"good.py"}
        assert admission.paths["good.py"].complete
        assert "syntax-error" in (admission.paths["bad.py"].reason or "")
        assert "prepared rust helper" in (admission.paths["mod.rs"].reason or "")
        assert "comma" in (admission.paths["x,y.ts"].reason or "")
        assert admission.paths["A.java"].state == "unsupported"
        assert admission.unsupported == {"A.java"}
        assert set(source.inventory.path_outcomes) == set(admission.paths) - {"A.java"}
        assert not pair.helpers
        missing, = admission.evidence("flow", scope="head", languages=["rust"])
        assert missing["status"] == "partial" and missing["omitted"] == 1
        javascript, = admission.evidence("flow", scope="head", languages=["javascript"])
        assert javascript["status"] == "partial" and "app.js" in javascript["source"]
        with pytest.raises(ValueError, match="known source languages"):
            admission.collectors(scope="head", languages=["pythno"])
        assert len(admission.collectors(scope="head", languages=["python"])) == 2
        requests = admission.collectors(scope="head")
        for required, expected in ((True, 2), (False, 1)):
            values = _inputs_with_plan(requests, required=required)
            values["coverage"].extend(admission.evidence("flow", scope="head"))
            result = build_drift_report(**values)
            assert result["exit_code"] == expected
            assert result["findings"] == _example("drift-and-review")["findings"]


def test_unsupported_languages_have_an_outcome_but_no_gap(repo, monkeypatch):
    _write(repo, "ok.py", "class Ok: pass")
    _write(repo, "tools/run.sh", "echo ok")
    _write(repo, "static/js/app.min.js", "function a(){}")
    _commit(repo, "base")
    _write(repo, "A.java", "class A {}")
    _commit(repo, "head")
    _protect(monkeypatch)
    # Neither consumer needs partial evidence, although no extractor reads these files.
    with _capture(repo) as pair:
        source = pair.head.accepted
        admission = source.admission
        assert admission.complete and pair.base.accepted.admission.complete
        assert admission.unsupported == {"A.java", "static/js/app.min.js", "tools/run.sh"}
        assert not any(admission.paths[path].complete for path in admission.unsupported)
        assert "shell" not in source.inventory.statuses and not source.inventory.failed
        assert [row["source"] for row in admission.evidence("flow", scope="head")] == ['["head","python","ok.py"]']
        java, = admission.evidence("flow", scope="head", languages=["java"])
        assert java["status"] == "partial" and java["reason"] == "Unsupported source language: java"
        request, row = admission.language_evidence("languages", scope="head")
        assert (row["origin"], row["source"]) == (request.origin, request.source) == ("languages", "head")
        assert (row["status"], row["observed"], row["emitted"]) == ("partial", 4, 1)
        assert "generated JavaScript bundle=1 (static/js/app.min.js), java=1 (A.java), shell=1 (tools/run.sh)" in row["reason"]
        supported = {path: item for path, item in admission.paths.items() if item.supported}
        _, row = replace(admission, paths=supported).language_evidence("languages", scope="head")
        assert (row["status"], row["observed"], row["reason"]) == ("complete", 1, None)


def test_deadline_includes_preparation_and_non_helper_work(repo, monkeypatch):
    _write(repo, "ok.py", "class Before: pass")
    _commit(repo, "base")
    _write(repo, "ok.py", "class After: pass")
    _commit(repo, "head")
    clock = SimpleNamespace(now=0)
    monkeypatch.setattr(drift_admission, "time", SimpleNamespace(monotonic=lambda: clock.now))
    original = drift.get_inventory_result

    def observe(request):
        clock.now += 3
        return original(request)

    monkeypatch.setattr(drift, "get_inventory_result", observe)
    with pytest.raises(drift.DriftSnapshotError, match="5s job budget.*Repeat"):
        with _capture(repo, timeout_seconds=5, allow_partial=True):
            pytest.fail("The second endpoint cannot start a fresh job budget")
    assert clock.now == 6


class _BatchHost(Host):
    """Use the native adapter with deterministic transport and response faults."""

    def __init__(self, binary, fault):
        super().__init__()
        self.binary = str(binary)
        self.fault = fault
        self.calls = []

    def run(self, args, **options):
        if args[0] != self.binary:
            return super().run(args, **options)
        path = args[args.index("--file-v1") + 1]
        self.calls.append((path, options["timeout"]))
        if path == "b.go":
            if self.fault == "timeout":
                raise subprocess.TimeoutExpired(args, options["timeout"])
            if self.fault == "failed":
                raise subprocess.CalledProcessError(1, args, stderr="helper failed")
        paths = [] if path == "b.go" else [path]
        return subprocess.CompletedProcess(args, 0, json.dumps({
            "schema_version": "llm-wiki-native-diagnostics/v1", "language": "go",
            "inventory": {p: {"classes": [], "functions": []} for p in paths},
            "outcomes": {p: {"extraction_state": "extracted", "reason": "inventory-entry",
                             "failure_scope": "file"} for p in paths},
        }), "")


@pytest.mark.parametrize("fault", ["failed", "timeout", "missing", "omitted"])
def test_missing_middle_batch_cannot_prove_deletion(repo, tmp_path, monkeypatch, fault):
    _write(repo, "ok.py", "class OK: pass")
    _commit(repo, "base")
    for path in ("a.go", "b.go", "c.go"):
        _write(repo, path, "package p")
    _commit(repo, "head")
    go = next(_prepared_handles(tmp_path / "store", None))
    host = _BatchHost(go.path, fault)
    monkeypatch.setattr(common, "MAX_ONLY_FILES_ARG_CHARS", 4)
    monkeypatch.setenv("LLM_WIKI_EXTRACTOR_TIMEOUT", "120")
    if fault == "omitted":
        monkeypatch.setattr(native_diagnostics, "chunk_source_files_for_cli",
                            lambda paths: [[paths[0]], [paths[-1]]])
    with using_host(host), _capture(
        repo, allow_partial=True, trusted_helpers=(go,), timeout_seconds=60,
    ) as pair:
        view = pair.head.accepted
        paths = view.admission.paths
        if fault == "omitted":
            assert [p for p, _ in host.calls] == ["a.go"]
            assert "batch differs" in (paths["b.go"].reason or "")
            assert not view.admission.complete and view.inventory.failed
            assert set(view.inventory.inventory) == {"ok.py"}
            return
        assert paths["a.go"].complete and paths["ok.py"].complete
        assert not paths["b.go"].complete and paths["b.go"].batch == 2
        reason = paths["b.go"].reason
        assert reason and "batch 2/3" in reason
        assert view.inventory.failed
        assert [p for p, _ in host.calls] == (["a.go", "b.go", "c.go"] if fault == "missing"
                                              else ["a.go", "b.go"])
        assert 0 < host.calls[1][1] <= host.calls[0][1] < 60
        if fault == "missing":
            assert paths["c.go"].complete and "outcome-not-reported" in reason
        else:
            assert paths["c.go"].state == "not-attempted"
            assert paths["b.go"].state == "failed"
            if fault == "timeout":
                assert "timed out (60s job budget)" in reason
        assert set(view.inventory.inventory) == {p for p, item in paths.items() if item.complete}
        row, = view.admission.evidence("module", scope="head", languages=("python",))
        assert row["status"] == "complete"


def test_directories_that_a_helper_skips_match_its_source():
    """The check names these files instead of waiting for a response."""
    scripts = Path(common.__file__).parent
    source = (scripts / "go_scripts/main.go").read_text(encoding="utf-8")
    skipped = {"go": set(re.findall(r'^\t"([^"]+)":\s+true,$', source, re.M))}
    source = (scripts / "rust_scripts/src/main.rs").read_text(encoding="utf-8")
    body = source.split("fn is_excluded_dir(name: &str) -> bool {")[1].split("\n}\n")[0]
    skipped["rust"] = set(re.findall(r'"([^"]+)"', body))
    assert skipped.keys() == drift_admission._SKIPPING_HELPERS
    for names in skipped.values():
        assert names - EXCLUDED_DIRS == drift_admission._SKIPPED_DIRECTORIES


class _TypeScriptHost(_PreparedHost):
    """Keep the same source bytes on both sides, corrupt only head responses."""

    def run(self, args, **options):
        response = super().run(args, **options)
        if "--only-files" not in args:
            return response
        root = Path(args[args.index("--src-dir") + 1])
        path = args[args.index("--only-files") + 1]
        data = json.loads(response.stdout)
        entry = data["inventory"].pop(path)
        data["inventory"][(root / path).as_posix()] = entry
        if root.name == "head":
            if path == "a.ts":
                data["inventory"][(root / "b.ts").as_posix()] = {"classes": [], "functions": []}
            elif path == "b.ts":
                data.update(outcomes={}, inventory={})
            elif path == "c.ts":
                data["outcomes"] = {}
            elif path == "d.ts":
                data["inventory"] = {}
                data["outcomes"][path].update(
                    extraction_state="no-documentable-content", reason="syntax-error",
                )
            elif path == "e.ts":
                data["outcomes"][path].update(extraction_state="failed", reason="syntax-error")
            elif path == "f.ts":
                data["inventory"][path] = entry
            elif path == "g.ts":
                response.stdout = '{"outcomes":{},' + json.dumps(data)[1:]
                return response
            elif path == "h.ts":
                response.stdout = json.dumps(data).replace(
                    '"reason":', '"reason":"syntax-error","reason":',
                )
                return response
            elif path == "i.ts":
                data["inventory"] = {}
            elif path == "j.ts":
                data["outcomes"][path]["retained_empty"] = True
            elif path == "k.ts":
                entry["functions"] = [None]
        response.stdout = json.dumps(data)
        return response


def test_typescript_unknown_ownership_never_proves_flow_deletion(repo, tmp_path, monkeypatch):
    broken = {f"{letter}.ts" for letter in "abcdefghijk"}
    for path in broken | {"0.ts", "z.ts"}:
        _write(repo, path, "export function F() {}")
    _write(repo, "ok.py", "def ok(): pass")
    _commit(repo, "base")
    _write(repo, "note.txt", "Only documentation changed")
    _commit(repo, "head")
    node = tmp_path / "node"
    node.write_bytes(b"runtime")
    go, ts = tuple(_prepared_handles(tmp_path / "store", node))
    monkeypatch.setattr(common, "MAX_ONLY_FILES_ARG_CHARS", 4)
    capture = _capture(repo, allow_partial=True, trusted_helpers=(ts,), scratch_parent=tmp_path)
    with using_host(_TypeScriptHost(tmp_path, go, ts, node)), capture as pair:
        assert pair.base.accepted.admission.complete
        view = pair.head.accepted
        assert view.inventory.failed and not view.admission.complete
        assert set(view.inventory.inventory) == {"0.ts", "z.ts", "ok.py"}
        for path in broken:
            outcome = view.admission.paths[path]
            assert not outcome.complete and "invalid diagnostics" in (outcome.reason or "")
        impact = discover_flow_impact(pair, rule="flow")
        assert not impact.evidence.complete
        assert impact.base.seeds == impact.base.conservative == {(path, "F") for path in broken}


def test_typescript_retained_empty_and_attributed_failure(tmp_path):
    data = {
        "schema_version": "llm-wiki-typescript-diagnostics/v1",
        "inventory": {"empty.ts": {"classes": [], "functions": [], "empty_module": True}},
        "outcomes": {
            "empty.ts": {"extraction_state": "extracted", "reason": "inventory-entry",
                         "retained_empty": True},
            "bad.ts": {"extraction_state": "failed", "reason": "syntax-error", "failure_scope": "file"},
        },
    }
    drift_admission._validate_typescript_batch(json.dumps(data), tmp_path, ["empty.ts", "bad.ts"])


class _RustHost(Host):
    """Model the prepared helper's batch-local impl linking without a toolchain."""

    def __init__(self, binary):
        super().__init__()
        self.binary = str(binary)

    def run(self, args, **options):
        if args[0] != self.binary:
            return super().run(args, **options)
        paths = [args[i + 1] for i, arg in enumerate(args) if arg == "--file-v1"]
        records = {p: {"classes": [], "functions": []} for p in paths}
        if "models.rs" in records:
            methods = [{"name": "Greet"}] if "methods.rs" in records else []
            records["models.rs"]["classes"] = [{"name": "User", "methods": methods}]
        elif "methods.rs" in records:
            records["methods.rs"]["functions"] = [{"name": "Greet"}]
        return subprocess.CompletedProcess(args, 0, json.dumps({
            "schema_version": "llm-wiki-native-diagnostics/v1", "language": "rust",
            "inventory": records,
            "outcomes": {p: {"extraction_state": "extracted", "reason": "inventory-entry",
                             "failure_scope": "file"} for p in paths},
        }), "")


def test_cold_rust_split_and_controls(repo, tmp_path, monkeypatch):
    cache = tmp_path / "store"
    stage = cache / "rust"
    stage.mkdir(parents=True)
    receipt = _native_build("rust", stage, _profile("rust", cache, tmp_path, "rustc"), tmp_path)
    root = stage / "artifact"
    path = helper_cache._artifact_path("rust", root)
    receipt.update(root=str(root), path=str(path))
    helper = drift.PreparedHelperHandle("rust", cache, "fixture", root, path, receipt)
    with using_host(_RustHost(path)):
        _check_cold_rust_split(repo, monkeypatch, helper)


def _check_cold_rust_split(repo, monkeypatch, helper):
    assert common.MAX_ONLY_FILES_ARG_CHARS == 60_000
    _write(repo, "lib.rs", "mod models;\npub use models::User;\nmod methods;\n")
    _write(repo, "models.rs", "pub struct User { pub id: u32 }\n")
    _write(repo, "methods.rs", "use super::User;\nimpl User { pub fn Greet(&self) -> u32 { self.id } }\n")
    _write(repo, "ok.py", "def ok(): pass")
    _commit(repo, "unchanged declarations")
    raw = []
    original = drift.get_inventory_result

    def observe(request):
        result = original(request)
        assert request.cache_options is result.cache_stats is None
        raw.append(result)
        return result

    monkeypatch.setattr(drift, "get_inventory_result", observe)
    print("Rust helper", helper.receipt["artifact_fingerprint"])
    # Keep absolute temporary paths short on hosts with legacy Windows limits.
    count, long = (700, 90) if os.name == "nt" else (300, 210)
    expected_hashes = {name: hashlib.sha256((repo / name).read_bytes()).hexdigest()
                       for name in ("models.rs", "methods.rs")}
    for variant, prefix, width in [("short", "mf", 8), ("together", "z", long), ("split", "mf", long)]:
        for path in repo.glob("*x.rs"):
            path.unlink()
        for i in range(count):
            _write(repo, f"{prefix}{i:03}".ljust(width, "x") + ".rs",
                   f"pub const FILLER_{i}: u8 = 1;\n")
        _commit(repo, variant)
        with _capture(repo, allow_partial=True, trusted_helpers=(helper,)) as pair:
            source = pair.head.accepted
            paths = source.admission.paths
            assert pair.helpers == {"rust": helper.receipt["artifact_fingerprint"]}
            assert paths["ok.py"].complete and "ok.py" in source.inventory.inventory
            assert not raw[-1].failed and len(raw[-1].path_outcomes) == count + 4
            inventory = raw[-1].inventory
            methods = [f"{c['name']}.{m['name']}" for c in inventory["models.rs"]["classes"]
                       for m in c.get("methods", [])]
            free = [f["name"] for f in inventory["methods.rs"]["functions"]]
            chunks = common.chunk_source_files_for_cli(source.snapshot.language_paths("rust"))
            digests = {name: hashlib.sha256((pair.head.root / name).read_bytes()).hexdigest()
                       for name in ("models.rs", "methods.rs")}
            print(variant, [(len(c), len(",".join(c))) for c in chunks], methods, free, digests)
            assert digests == expected_hashes
            assert paths["methods.rs"].batch == 1
            assert paths["models.rs"].batch == (2 if variant == "split" else 1)
            assert len(chunks) == (1 if variant == "short" else 2)
            if variant != "split":
                assert methods == ["User.Greet"] and free == []
            else:
                assert methods == [] and free == ["Greet"]
            if variant == "short":
                assert source.admission.complete and not source.inventory.failed
            else:
                assert not source.admission.complete and source.inventory.failed
                assert "ownership is incomplete across 2" in (paths["models.rs"].reason or "")
                assert set(source.inventory.inventory) == {"ok.py"}

"""Cold drift decisions over real Git histories, independent of local integrity."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from llm_wiki_cli import api, cli
from llm_wiki_cli.extractors import common
from llm_wiki_cli.services import (
    ci_report, documentation_model_policy, drift_check, drift_snapshots, helper_cache, team,
)
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_render import render_drift_reports
from llm_wiki_cli.services.drift_report import validate_drift_report
from llm_wiki_cli.services.drift_snapshots import PreparedHelperHandle
from llm_wiki_cli.services.metrics import METRICS_FILENAME
from llm_wiki_engine.host import using_host
from tests.test_change_selection import git
from tests.test_drift_admission import _RustHost
from tests.test_drift_check_cli import _call
from tests.test_drift_snapshots import _forbidden, _protect, _state
from tests.test_exact_change_ranges import _commit, _write
from tests.test_helper_cache import _native_build, _profile


_ROOTS = ("--src-dir", "src", "--wiki-dir", "wiki")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    root = tmp_path / "source"
    root.mkdir()
    git(root, "init", "-q")
    monkeypatch.chdir(root)
    _write(root, "src/app.py", "def read(key: int): return key\n")
    return root


@pytest.fixture
def check(monkeypatch, capsys, tmp_path):
    def run(root, base, head, exit_code, *, jobs="1", markdown=False):
        capsys.readouterr()
        before = _state(root)
        args = ("--check", "--diff", f"{base}..{head}", *_ROOTS, "--jobs", jobs,
                "--helper-cache-dir", str(tmp_path / "absent"))
        with monkeypatch.context() as patch:
            patch.chdir(root)
            _protect(patch)
            patch.setattr(documentation_model_policy, "select_documentation_model", _forbidden)
            status, streams = _call(patch, capsys, *args, "--format", "json")
            assert streams.out, streams.err
            document = json.loads(streams.out)
            assert status == exit_code, [
                (row["rule"], row["reason"]) for row in document["coverage"]
                if row["status"] in {"partial", "unavailable"} and document["rules"][row["rule"]]["required"]
            ]
            validate_drift_report(document)
            assert document["exit_code"] == status
            assert document["decision"] == ("clean", "drift", "incomplete")[exit_code]
            assert document["comparison"]["base_sha"] == base
            assert document["comparison"]["head_sha"] == head
            assert document["writer"]["disposition"] == "not-evaluated"
            if markdown:
                code, human = _call(patch, capsys, *args, "--format", "markdown")
                assert code == status
                assert human.out == render_drift_reports(document).markdown
        assert _state(root) == before
        assert not (tmp_path / "absent").exists()
        return document, streams.out

    return run


def test_cold_range_across_workspaces_workers_and_staged_repairs(repo, tmp_path, check):
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "current wiki")
    _write(repo, "src/app.py", "def read(key: str): return key\n")
    stale = _commit(repo, "change signature")
    api.sync_wiki("src", "wiki")
    repaired = _commit(repo, "repair generated table")
    _write(repo, "src/app.py", "def read(:\n")
    broken = _commit(repo, "invalid syntax")
    clone = tmp_path / "different workspace"
    git(tmp_path, "clone", "-q", "--no-local", str(repo), str(clone))
    git(clone, "restore", "--source", repaired, "--staged", "--worktree", "--", "src")
    _write(clone, "wiki/modules/app.md", "# Uncommitted page\n")
    _write(clone, "src/untracked.py", "raise RuntimeError('uncommitted source')\n")

    for head, expected in ((stale, 1), (repaired, 0), (broken, 2)):
        report, original = check(repo, base, head, expected, markdown=True)
        for jobs in ("2", "auto"):
            repeated, output = check(clone, base, head, expected, jobs=jobs)
            assert repeated["decision_digest"] == report["decision_digest"]
            assert output == original
        if head == stale:
            assert any(row["target"]["path"] == "modules/app.md" and row["kind"] == "structural"
                       and "Functions" in row["target"]["section"] for row in report["findings"])
        elif head == repaired:
            assert not report["findings"]
        else:
            assert any(row["status"] in {"partial", "unavailable"} and "app.py" in row["source"]
                       for row in report["coverage"])


def test_policy_proposal_cannot_waive_current_drift(repo, check):
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "accepted policy")
    proposed = team.default_team_config("wiki", ownership={
        "mode": "trunk", "writer_branches": ["docs/wiki-sync"],
    })
    _write(repo, team.TEAM_CONFIG_PATH, json.dumps(proposed))
    policy = _commit(repo, "propose trunk ownership")
    review, _ = check(repo, base, policy, 0)
    assert [(row["rule"], row["kind"]) for row in review["findings"]] == [("local-policy", "review")]
    _write(repo, "src/app.py", "def read(key: str): return key\n")
    stale = _commit(repo, "stale wiki and changed policy")
    report, _ = check(repo, base, stale, 1)
    assert report["comparison"]["policy_digest"] == review["comparison"]["policy_digest"]
    assert {row["kind"] for row in report["findings"]} == {"review", "structural"}


def test_shallow_history_requires_both_exact_objects(repo, tmp_path, monkeypatch, capsys, check):
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "older baseline")
    _write(repo, "src/app.py", "def read(key: str): return key\n")
    stale = _commit(repo, "stale")
    _write(repo, "src/app.py", "def read(key: str): return key  # unchanged signature\n")
    head = _commit(repo, "carry debt")
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "--no-local", "--depth=2", "-q", str(repo), str(shallow))
    assert git(shallow, "rev-parse", "--is-shallow-repository") == "true"
    monkeypatch.chdir(shallow)
    capsys.readouterr()
    before = _state(shallow)
    code, streams = _call(monkeypatch, capsys, "--check", "--diff", f"{base}..{head}", *_ROOTS,
                          "--format", "json")
    assert code == 2 and not streams.out and "base --diff endpoint" in streams.err
    assert _state(shallow) == before
    report, _ = check(shallow, stale, head, 0)
    assert report["comparison"]["baseline"] == "verified"
    assert [(row["kind"], row["target"]["path"]) for row in report["findings"]] == [("base-debt", "modules/app.md")]


def test_legacy_integrity_checks_the_worktree_independently(repo, monkeypatch, capsys, check):
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "current wiki")
    _write(repo, "src/app.py", "def read(key: str): return key\n")
    stale = _commit(repo, "stale wiki")
    for expected in (1, 0):
        if not expected:
            api.sync_wiki("src", "wiki")
        capsys.readouterr()
        before = _state(repo)
        monkeypatch.setattr("sys.argv", [
            "llm-wiki", "ci-check", *_ROOTS, "--format", "json", "--require-fresh", "--no-cache",
            "--no-plugins", "--helper-preparation", "never", "--no-report",
        ])
        try:
            cli.main()
            code = 0
        except SystemExit as result:
            code = result.code
        streams = capsys.readouterr()
        assert code == expected, streams.out[:1000]
        ci_report.validate_ci_check_payload(json.loads(streams.out), cli_exit=expected)
        # Legacy validation records metrics even with --no-report.
        after = _state(repo)
        changed = {path for path in before.keys() | after.keys() if before.get(path) != after.get(path)}
        assert changed <= {Path(".git"), Path(".git") / METRICS_FILENAME}
        check(repo, base, stale, 1)


def test_ninth_hop_changes_evidence_without_inventing_a_diagram_repair(repo, monkeypatch, check):
    chain = "__all__ = ['run']\ndef run(): step1()\n" + "".join(
        f"def step{i}(): step{i + 1}()\n" for i in range(1, 9)
    )
    _write(repo, "src/app.py", chain + "def step9(): print('old')\n")
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "display prefix")
    _write(repo, "src/app.py", chain + "def step9(): open('new')\n")
    head = _commit(repo, "mutate ninth hop")
    verify = drift_check.verify_generated_content
    results = []

    def observe(*args, **kwargs):
        result = verify(*args, **kwargs)
        results.append(result)
        return result

    monkeypatch.setattr(drift_check, "verify_generated_content", observe)
    report, _ = check(repo, base, head, 0)
    result, = results
    path = "flows/api-run.md"
    before, after = result.base_flows[path], result.head_flows[path]
    assert before.depth_truncated and after.depth_truncated
    assert before.scoped == after.scoped and before.digest != after.digest
    assert not any(row["target"]["path"] == path for row in report["findings"])
    for scope in ("base", "head"):
        assert not report["rules"][f"flow-closure-{scope}"]["required"]

    def clipped(*args, **kwargs):
        return verify(*args, **kwargs, lookup_limits=LookupLimits(pages=1))

    monkeypatch.setattr(drift_check, "verify_generated_content", clipped)
    limited, _ = check(repo, base, head, 2)
    assert any(limited["rules"][row["rule"]]["required"] and row["status"] in {"partial", "unavailable"}
               and "budget" in row["reason"].lower() for row in limited["coverage"])


def test_split_rust_ownership_cannot_certify_a_required_range(repo, tmp_path, monkeypatch, check):
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "verified Python baseline")
    _write(repo, "src/methods.rs", "use super::User; impl User { pub fn Greet(&self) {} }\n")
    _write(repo, "src/models.rs", "pub struct User;\n")
    head = _commit(repo, "add Rust declarations")

    # Exercise the actual adapter with a batch-local helper response. Change
    # only the argument boundary, keeping both Git objects and receipt fixed.
    cache = tmp_path / "store"
    stage = cache / "rust"
    stage.mkdir(parents=True)
    receipt = _native_build("rust", stage, _profile("rust", cache, tmp_path, "rustc"), tmp_path)
    root = stage / "artifact"
    path = helper_cache._artifact_path("rust", root)
    receipt.update(root=str(root), path=str(path))
    handle = PreparedHelperHandle("rust", cache, "fixture", root, path, receipt)
    monkeypatch.setattr(drift_check, "_trusted_helpers", lambda *_: (handle,))
    # The CLI accepts --jobs as a ceiling and currently uses a serial
    # capture. Also exercise the real two-worker inventory planner directly.
    inventory = drift_snapshots.get_inventory_result
    workers = []

    def observe(request):
        assert request.cache_options is None and not request.include_plugins
        result = inventory(replace(request, parallel_jobs=limit))
        workers.append(result.extraction_job_plan.effective_workers)
        return result

    monkeypatch.setattr(drift_snapshots, "get_inventory_result", observe)
    with using_host(_RustHost(path)):
        limit = 1
        joined, original = check(repo, base, head, 1)
        assert workers == [1, 1]
        workers.clear()
        limit = 2
        _, repeated = check(repo, base, head, 1, jobs="2")
        assert workers == [1, 2]
        assert repeated == original
        limit = 1
        monkeypatch.setattr(common, "MAX_ONLY_FILES_ARG_CHARS", len("methods.rs"))
        split, _ = check(repo, base, head, 2)
    assert joined["comparison"]["helpers"] == split["comparison"]["helpers"] == {
        "rust": receipt["artifact_fingerprint"],
    }
    assert any(row["kind"] == "structural" for row in joined["findings"])
    gaps = [row for row in split["coverage"] if split["rules"][row["rule"]]["required"]
            and "ownership is incomplete across 2" in (row["reason"] or "")]
    for name in ("methods.rs", "models.rs"):
        assert any(name in row["source"] and row["status"] == "partial" for row in gaps)

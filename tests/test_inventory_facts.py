"""Per-file analysis is evidence only for the path and inputs that produced it."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from llm_wiki_cli.services import inventory_cache
from llm_wiki_cli.services.extraction_service import InventoryRequest, get_inventory_result
from llm_wiki_cli.services.imports import build_module_path_resolver
from llm_wiki_cli.services.inventory_cache import CACHE_FILENAME, InventoryCacheOptions
from llm_wiki_cli.services.source_snapshot import build_source_snapshot


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = Path("src")
    root.mkdir()
    (root / "a.py").write_text("class A: pass\n")
    (root / "b.py").write_text("from a import A\nclass B(A): pass\n")
    return root


def extract(root, *, cache="cache", enabled=True, **kwargs):
    return get_inventory_result(InventoryRequest(
        root, deep=True, include_plugins=False,
        cache_options=InventoryCacheOptions(enabled=enabled, cache_dir=cache),
        **kwargs,
    ))


def facts(result):
    assert not result.failed and result.source_snapshot
    return (result.inventory, result.statuses, result.source_snapshot.all_source_paths,
            result.source_snapshot.hashes_for(), result.data_effect_observations,
            result.import_observations, result.extraction_cache_hashes)


@pytest.mark.parametrize("damage", ["invented", "partial", "swapped", "missing", "legacy"])
def test_writable_cache_cannot_certify_itself(project, damage):
    expected = extract(project)
    cache = Path("cache", CACHE_FILENAME)
    payload = json.loads(cache.read_bytes())
    entry = payload["files"]["a.py"]
    if damage == "invented":
        entry["inventory"]["classes"][0]["name"] = "Pretend"
    elif damage == "partial":
        entry["inventory"] = {}
    elif damage == "swapped":
        entry["inventory"] = payload["files"]["b.py"]["inventory"]
    elif damage == "missing":
        del payload["files"]["a.py"]
    else:
        payload.pop("raw_fact_schema", None)
    cache.write_text(json.dumps(payload))
    actual = extract(project)
    assert facts(actual) == facts(expected) == facts(extract(project, enabled=False))
    assert actual.cache_stats and actual.cache_stats.hits == (0 if damage == "legacy" else 1)
    assert actual.cache_stats.fresh_extracted == 2 - actual.cache_stats.hits


def test_cache_transplant_lacks_an_independent_witness(project):
    expected = extract(project)
    Path("copy").mkdir()
    Path("copy", CACHE_FILENAME).write_bytes(Path("cache", CACHE_FILENAME).read_bytes())
    actual = extract(project, cache="copy")
    assert facts(actual) == facts(expected)
    assert actual.cache_stats and actual.cache_stats.fresh_extracted == 2


def test_partial_snapshot_does_not_prune_full_scope(project):
    expected = extract(project)
    before = Path("cache", CACHE_FILENAME).read_bytes()
    subset = build_source_snapshot(project, only_files=["b.py"])
    result = extract(project, source_snapshot=subset)
    assert set(result.inventory) == {"b.py"}
    assert Path("cache", CACHE_FILENAME).read_bytes() == before
    assert facts(extract(project)) == facts(expected)


def test_merge_relinks_changed_and_removed_providers_and_resolver(project):
    for package in ("one", "two"):
        (project / package).mkdir()
    marker = project / "pyproject.toml"
    marker.write_text('[project]\nname="sample"\n[tool.setuptools.package-dir]\n""="one"\n')
    provider = project / "one" / "model.py"
    provider.write_text("from pydantic import BaseModel\nclass Model(BaseModel): pass\n")
    other = project / "two" / "model.py"
    other.write_text("class Model: pass\n")
    (project / "b.py").write_text("from model import Model\nclass B(Model): pass\n")
    options: dict[str, Any] = dict(capture_import_observations=True, capture_data_effect_observations=True)
    first = extract(project, **options)
    assert first.inventory["b.py"]["classes"][0]["model_kind"] == "pydantic"
    marker.write_text(marker.read_text().replace('"one"', '"two"'))
    second = extract(project, **options)
    assert facts(second) == facts(extract(project, enabled=False, **options))
    assert second.cache_stats and second.cache_stats.hits == 4
    assert build_module_path_resolver(second.inventory).candidates("model", "b.py") == {"two/model.py"}
    assert "model_kind" not in second.inventory["b.py"]["classes"][0]
    other.write_text(provider.read_text())
    provider.unlink()
    third = extract(project, **options)
    assert facts(third) == facts(extract(project, enabled=False, **options))
    assert third.inventory["b.py"]["classes"][0]["model_kind"] == "pydantic"
    assert third.cache_stats and (third.cache_stats.hits, third.cache_stats.changed, third.cache_stats.deleted) == (2, 1, 1)
    other.unlink()
    last = extract(project, **options)
    assert facts(last) == facts(extract(project, enabled=False, **options))
    assert "model_kind" not in last.inventory["b.py"]["classes"][0]
    assert set(json.loads(Path("cache", CACHE_FILENAME).read_bytes())["files"]) == {"a.py", "b.py"}


def test_richer_sidecar_cache_preserves_clean_raw_hashes_on_simple_request(project):
    rich = extract(project, capture_import_observations=True, capture_data_effect_observations=True)
    simple = extract(project)
    assert simple.cache_stats and simple.cache_stats.hits == 2
    assert rich.extraction_cache_hashes != simple.extraction_cache_hashes
    assert facts(simple) == facts(extract(project, enabled=False))


def test_mixed_scope_only_reextracts_the_foreign_row(project):
    extract(project, cache="other", include_empty=True)
    donor = json.loads(Path("other", CACHE_FILENAME).read_bytes())
    original = extract(project)
    cache = Path("cache", CACHE_FILENAME)
    payload = json.loads(cache.read_bytes())
    payload["files"]["a.py"] = donor["files"]["a.py"]
    cache.write_text(json.dumps(payload))
    result = extract(project)
    assert result.cache_stats and result.cache_stats.hits == result.cache_stats.stale == 1
    assert facts(result) == facts(original) == facts(extract(project, enabled=False))
    assert donor["files"]["a.py"]["scope"] != json.loads(cache.read_bytes())["files"]["a.py"]["scope"]


def test_receipt_directory_redirect_or_inside_source_is_not_used(project, tmp_path, monkeypatch):
    from llm_wiki_cli.services import inventory_trust

    expected = extract(project, enabled=False)
    redirect = tmp_path / "redirect"
    outside = tmp_path / "outside"
    outside.mkdir()
    redirect.symlink_to(outside, target_is_directory=True)
    for private in (redirect, project.resolve() / "receipts"):
        monkeypatch.setattr(inventory_trust, "_private_directory", lambda: private)
        for _ in range(2):
            result = extract(project)
            assert result.cache_stats and result.cache_stats.fresh_extracted == 2
            assert "receipts unavailable" in result.cache_stats.load_error
            assert facts(result) == facts(expected)
    assert not (project / "receipts").exists() and not list(outside.iterdir())


def test_disabled_and_implementation_requests_never_touch_local_receipts(project, monkeypatch):
    from llm_wiki_cli.services import inventory_trust

    def unexpected(*args):
        pytest.fail("ordinary receipt accessed outside its trust boundary")

    monkeypatch.setattr(inventory_trust, "read_receipts", unexpected)
    monkeypatch.setattr(inventory_trust, "write_receipts", unexpected)
    extract(project, enabled=False)
    extract(project, only_files=["a.py"])
    extract(project, capture_path_outcomes=True)
    assert not Path("cache", CACHE_FILENAME).exists()
    for _ in range(2):
        result = extract(project, capture_implementation_observations=True)
        assert result.cache_stats and result.cache_stats.fresh_extracted == 2


def test_bounded_inventory_read_miss_does_not_replace_with_an_unreadable_capture(project, monkeypatch):
    result = extract(project)
    cache = Path("cache", CACHE_FILENAME)
    data = cache.read_bytes()
    monkeypatch.setattr(inventory_cache, "MAX_INVENTORY_BYTES", len(data))
    exact = extract(project)
    assert exact.cache_stats and exact.cache_stats.hits == 2
    monkeypatch.setattr(inventory_cache, "MAX_INVENTORY_BYTES", len(data) - 1)
    over = extract(project)
    assert facts(over) == facts(result)
    assert over.cache_stats and over.cache_stats.hits == 0 and over.cache_stats.fresh_extracted == 2
    assert over.cache_stats.status == "save_failed" and cache.read_bytes() == data


def test_reused_snapshot_and_per_file_reuse_are_counted_separately(project, monkeypatch):
    from llm_wiki_cli.services import sync_analysis_cache
    from tests.test_sync_analysis_cache import edit, sync
    from llm_wiki_cli import api

    (project / "a.py").rename(project / "app.py")
    api.bootstrap_wiki("src", "wiki")
    edit()
    sync()
    observed = []
    restore = sync_analysis_cache.inventory_result

    def inspect(*args):
        result = restore(*args)
        observed.append(result.cache_stats)
        return result

    monkeypatch.setattr(sync_analysis_cache, "inventory_result", inspect)
    edit(text="Another authored line.")
    sync()
    stats, = observed
    assert stats and stats.snapshot_hits == 1 and stats.snapshot_files == 2
    assert stats.hits == stats.fresh_extracted == stats.helper_hits == 0
    assert "whole snapshots reused: 1 (2 file(s))" in "\n".join(inventory_cache.format_cache_stats(stats))


def test_changed_prepared_helper_rejects_mixed_rows_and_reports_builds(project, tmp_path, monkeypatch):
    from llm_wiki_cli.services import extraction_service, helper_cache
    from llm_wiki_cli.services.helper_runtime import helper_operation
    from tests.test_helper_cache import _native_build, _profile

    (project / "App.hs").write_text("module App where\n")
    root = tmp_path / "helpers"
    toolchain = "ghc 9.6.7"

    class Extractor:
        def extract(self, src_dir):
            return {"App.hs": {"language": "haskell", "classes": [], "functions": []}}

    original = extraction_service._load_extractor
    monkeypatch.setattr(extraction_service, "_load_extractor",
                        lambda entry: Extractor() if "haskell" in entry else original(entry))
    monkeypatch.setattr(helper_cache, "_profile", lambda *args: _profile(*args, toolchain=toolchain))
    monkeypatch.setattr(helper_cache, "_build", _native_build)
    with helper_operation("auto", cache_dir=root):
        first = extract(project)
        second = extract(project)
        assert first.cache_stats and first.cache_stats.helper_builds == 1 and first.cache_stats.helper_hits == 0
        assert second.cache_stats and second.cache_stats.helper_hits == 1 and second.cache_stats.hits == 3
    cache = Path("cache", CACHE_FILENAME)
    donor = json.loads(cache.read_bytes())
    toolchain = "ghc 9.8.4"
    with helper_operation("auto", cache_dir=root):
        changed = extract(project)
        assert changed.cache_stats and changed.cache_stats.helper_builds == 1 and changed.cache_stats.hits == 0
        payload = json.loads(cache.read_bytes())
        payload["files"]["App.hs"] = donor["files"]["App.hs"]
        cache.write_text(json.dumps(payload))
        mixed = extract(project)
        assert mixed.cache_stats and mixed.cache_stats.helper_hits == 1
        assert (mixed.cache_stats.hits, mixed.cache_stats.fresh_extracted) == (2, 1)
        assert facts(mixed) == facts(changed) == facts(extract(project, enabled=False))
    toolchain = "ghc 9.10.1"
    with helper_operation("auto", cache_dir=root):
        # A previous consumer may not have requested any cache diagnostics.
        first = get_inventory_result(InventoryRequest(project, deep=True, include_plugins=False))
        assert not first.failed and first.cache_stats is None
        reused = extract(project)
        assert reused.cache_stats and reused.cache_stats.helper_hits == 1
        assert reused.cache_stats.helper_builds == 0


def test_reordered_transport_cannot_change_observed_mapping_order(project):
    clean = extract(project)
    cache = Path("cache", CACHE_FILENAME)
    payload = json.loads(cache.read_bytes(), object_pairs_hook=lambda pairs: dict(reversed(pairs)))
    cache.write_text(json.dumps(payload))
    restored = extract(project)
    assert restored.cache_stats and restored.cache_stats.hits == 2
    assert json.dumps(restored.inventory) == json.dumps(clean.inventory)


def test_source_change_after_planning_invalidates_verified_hits(project):
    from llm_wiki_cli.services.source_snapshot import SourceSnapshotMutationError

    extract(project)
    before = Path("cache", CACHE_FILENAME).read_bytes()

    def change(_plan):
        (project / "a.py").write_text("class Changed: pass\n")

    with pytest.raises(SourceSnapshotMutationError, match="source changed"):
        extract(project, plan_reporter=change)
    assert Path("cache", CACHE_FILENAME).read_bytes() == before


def test_unqualified_provider_falls_back_without_accepting_or_overwriting(project, monkeypatch):
    from llm_wiki_cli.services import analysis_capture

    expected = extract(project)
    original = Path("cache", CACHE_FILENAME).read_bytes()
    monkeypatch.setattr(analysis_capture, "capture_analysis", lambda *args, **kwargs: {})
    fresh = extract(project)
    assert fresh.cache_stats and fresh.cache_stats.status == "invalid"
    assert fresh.cache_stats.hits == 0 and fresh.cache_stats.fresh_extracted == 2
    assert fresh.inventory == expected.inventory
    assert Path("cache", CACHE_FILENAME).read_bytes() == original


@pytest.mark.parametrize("value", [None, [], {"llm-wiki/extractor/python": {}},
                                   {"agent-wiki-cli": {"implementation": "unknown", "runtime": {}}}])
@pytest.mark.parametrize("enabled", [False, True])
def test_unknown_provider_never_authenticates_inventory(project, monkeypatch, value, enabled):
    from llm_wiki_cli.services import analysis_capture, inventory_trust

    expected = extract(project)
    cache = Path("cache", CACHE_FILENAME)
    original = cache.read_bytes()
    monkeypatch.setattr(analysis_capture, "capture_analysis", lambda *args, **kwargs: value)
    monkeypatch.setattr(inventory_trust, "read_receipts", lambda *args: pytest.fail("unqualified receipt"))
    result = extract(project, enabled=enabled)
    assert result.inventory == expected.inventory
    assert result.cache_stats and result.cache_stats.hits == 0
    assert result.analysis_components is None
    assert cache.read_bytes() == original


def test_inventory_transport_uses_canonical_utf8_and_exact_byte_limit(project, monkeypatch):
    from llm_wiki_engine.canonical_json import compact_line_bytes

    (project / "a.py").write_text('class A:\n    """Café 雪"""\n', encoding="utf-8")
    initial = extract(project)
    cache = Path("cache", CACHE_FILENAME)
    payload = cache.read_bytes()
    assert payload == compact_line_bytes(json.loads(payload))
    assert "Café 雪".encode() in payload
    monkeypatch.setattr(inventory_cache, "MAX_INVENTORY_BYTES", len(payload))
    cache.unlink()
    rewritten = extract(project)
    assert rewritten.cache_stats and rewritten.cache_stats.saved_entries == 2
    assert payload == cache.read_bytes()
    assert facts(initial) == facts(rewritten)


def test_one_transient_read_failure_does_not_authorize_an_empty_entry(project, monkeypatch):
    from llm_wiki_cli.extractors import python_extractor
    import sys

    target = (project / "a.py").resolve()
    read = Path.read_bytes
    errors = []

    def interrupted(path):
        if path == target and sys._getframe(1).f_code.co_filename == python_extractor.__file__:
            errors.append(path)
            raise OSError("one failed parser read")
        return read(path)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "read_bytes", interrupted)
        failed = extract(project, include_empty=True)
    assert errors == [target] and "a.py" not in failed.inventory
    assert "a.py" not in failed.extraction_cache_hashes
    restored = extract(project, include_empty=True)
    assert facts(restored) == facts(extract(project, include_empty=True, enabled=False))
    assert restored.cache_stats and restored.cache_stats.fresh_extracted >= 1


@pytest.mark.parametrize("enabled", [False, True])
def test_failed_parse_blocks_whole_snapshot_but_valid_empty_and_alias_do_not(project, enabled):
    from dataclasses import asdict
    from llm_wiki_cli.services.sync_analysis_cache import _complete_roster

    (project / "empty.py").write_text("# A valid empty file\n")
    (project / "alias.py").write_text("import sys as _sys\nimport a as _a\n_sys.modules[__name__] = _a\n")
    broken = project / "broken.py"
    broken.write_text("def broken(:\n")

    def qualified(result):
        return _complete_roster(result.source_snapshot, result.extraction_cache_hashes,
                                {key: asdict(value) for key, value in result.statuses.items()})

    failed = extract(project, enabled=enabled, capture_implementation_observations=True)
    assert not qualified(failed)
    assert "broken.py" not in failed.extraction_cache_hashes
    broken.unlink()
    valid = extract(project, enabled=enabled, capture_implementation_observations=True)
    assert qualified(valid)
    assert {"alias.py", "empty.py"} <= valid.extraction_cache_hashes.keys()


def test_sync_refuses_unparsed_snapshot_until_the_source_is_repaired(project, monkeypatch, capsys):
    from llm_wiki_cli import api
    from llm_wiki_cli.services import sync_analysis_cache
    from llm_wiki_engine.knowledge_loader import load_knowledge_state
    from tests.test_sync_analysis_cache import edit, sync

    (project / "a.py").rename(project / "app.py")
    (project / "empty.py").write_text("# valid empty input\n")
    broken = project / "broken.py"
    broken.write_text("def broken(:\n")
    api.bootstrap_wiki("src", "wiki")
    observed = []
    restore = sync_analysis_cache.inventory_result

    def inspect(*args):
        observed.append(True)
        return restore(*args)

    monkeypatch.setattr(sync_analysis_cache, "inventory_result", inspect)
    for text in ("Review first draft.", "Keep this prose."):
        edit(text=text)
        sync()
        assert "skipped (incomplete-inventory)" in capsys.readouterr().out
        assert not Path("cache", sync_analysis_cache.FILENAME).exists()
        knowledge = load_knowledge_state("wiki").knowledge
        assert knowledge and sync_analysis_cache.EXTENSION not in knowledge.extensions
    assert not observed
    broken.write_text("class Restored: pass\n")
    sync()
    assert Path("wiki/entities/Restored.md").is_file()
    assert not observed
    payload = json.loads(Path("cache", sync_analysis_cache.FILENAME).read_bytes())
    assert {"broken.py", "empty.py"} <= payload["extraction_cache_hashes"].keys()
    edit(text="Keep this final text.")
    sync()
    assert observed == [True]
    assert "Keep this final text." in Path("wiki/modules/app.md").read_text()


@pytest.mark.parametrize("language,path", [("go", "empty.go"), ("haskell", "App.hs")])
def test_local_helper_missing_row_is_not_a_qualified_empty_module(project, tmp_path, monkeypatch, language, path):
    from llm_wiki_cli.services import extraction_service, extractor_helpers
    from tests.test_helper_preparation import _prepare_fixture

    (project / path).write_text("package app\n" if language == "go" else "module App where\n")
    root = tmp_path / "helpers"
    _prepare_fixture(language, root / extractor_helpers.HELPER_CACHE_DIRNAME)
    calls = []

    class Extractor:
        def extract(self, src_dir):
            calls.append(src_dir.source_files)
            if len(calls) == 1:
                return {}
            return {path: {"language": language, "classes": [], "functions": []}}

    original = extraction_service._load_extractor
    monkeypatch.setattr(extraction_service, "_load_extractor",
                        lambda entry: Extractor() if language + "_extractor" in entry else original(entry))
    failed = extract(project, helper_cache_dir=str(root))
    assert not failed.failed and path not in failed.extraction_cache_hashes
    restored = extract(project, helper_cache_dir=str(root))
    assert path in restored.inventory and path in restored.extraction_cache_hashes
    assert facts(restored) == facts(extract(project, helper_cache_dir=str(root), enabled=False))
    reused = extract(project, helper_cache_dir=str(root))
    assert reused.cache_stats and reused.cache_stats.hits == 3 and reused.cache_stats.fresh_extracted == 0
    assert facts(reused) == facts(restored)


def test_missing_helper_keeps_ci_failure_report_valid_with_or_without_inventory_cache(project, tmp_path, capsys):
    from types import SimpleNamespace
    from llm_wiki_cli import api
    from llm_wiki_cli.commands import ci_check_cmd
    from llm_wiki_cli.services import ci_report
    from llm_wiki_cli.services.helper_runtime import helper_operation

    api.bootstrap_wiki("src", "wiki")
    (project / "main.go").write_text("package main\nfunc Run() {}\n")
    helpers = tmp_path / "empty"
    helpers.mkdir()
    capsys.readouterr()
    for enabled in (False, True):
        args = SimpleNamespace(src_dir="src", wiki_dir="wiki", no_cache=not enabled,
                               cache_dir="cache" if enabled else None, no_report=True, no_plugins=True,
                               report_schema="v4", format="json", helper_cache_dir=str(helpers))
        with helper_operation("never", cache_dir=helpers), pytest.raises(SystemExit) as exit_code:
            ci_check_cmd.run(args)
        assert exit_code.value.code == 1
        report = ci_report.validate_ci_check_payload(json.loads(capsys.readouterr().out), cli_exit=1)
        assert not report["ok"]
        if enabled:
            assert report["runtime"]["cache"]["status"] == "invalid"
            assert "unqualified-helper" in report["runtime"]["cache"]["load_error"]


def test_typescript_sparse_receipts_bind_forward_slash_windows_paths():
    from pathlib import PureWindowsPath
    from llm_wiki_cli.extractors.ts_extractor import _diagnostic_records

    root = PureWindowsPath("C:/src tree")
    absolute = "C:/src tree/lib/a.ts"
    payload = {
        "inventory": {absolute: {"classes": [], "functions": [{"name": "run"}]}},
        "outcomes": {
            "lib/a.ts": {"extraction_state": "extracted", "reason": "inventory-entry"},
            "empty.js": {"extraction_state": "no-documentable-content", "reason": "no-documentable-content"},
        },
    }
    records, outcomes = _diagnostic_records(payload, ["lib/a.ts", "empty.js"], root)
    assert set(records) == {absolute}
    assert set(outcomes) == {"lib/a.ts", "empty.js"}


@pytest.mark.parametrize("damage", ["missing", "foreign", "failed", "empty", "wrong-reason", "duplicate", "malformed"])
def test_contradictory_typescript_receipts_cannot_qualify_a_batch(project, damage):
    from subprocess import CompletedProcess
    from llm_wiki_cli.extractors.ts_extractor import TypeScriptExtractor

    record = {"classes": [], "functions": [{"name": "run"}]}
    absolute = (project / "app.ts").resolve().as_posix()
    row = {"extraction_state": "extracted", "reason": "inventory-entry"}
    payload = {"schema_version": "llm-wiki-typescript-diagnostics/v1",
               "inventory": {absolute: record}, "outcomes": {"app.ts": row}}
    if damage == "missing":
        payload["outcomes"].clear()
    elif damage == "foreign":
        payload["inventory"] = {"../app.ts": record}
    elif damage == "failed":
        row.update(extraction_state="failed", reason="syntax-error", failure_scope="file")
    elif damage == "empty":
        row.update(extraction_state="no-documentable-content", reason="no-documentable-content")
    elif damage == "wrong-reason":
        row.update(reason="syntax-error")
    elif damage == "duplicate":
        payload["inventory"]["app.ts"] = record
    else:
        record["functions"] = [{}]
    helper = TypeScriptExtractor()
    output = CompletedProcess([], 0, json.dumps(payload), "")
    assert not helper._load_inventory(output, diagnostics=True, paths=["app.ts"], src_dir=str(project))
    assert helper.last_error and not helper.last_path_outcomes

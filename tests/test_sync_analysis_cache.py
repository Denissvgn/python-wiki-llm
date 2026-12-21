"""Cache custody, real-input invalidation, ownership parity and write recovery."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from llm_wiki_cli.commands import sync_cmd, bootstrap_cmd
from llm_wiki_cli import api
from llm_wiki_cli.services import sync_analysis_cache, knowledge_generation
from llm_wiki_engine.knowledge_loader import load_knowledge_state
from llm_wiki_cli.services.lint_service import build_report


def sync(wiki="wiki", **kwargs):
    args = dict(src_dir="src", wiki_dir=wiki, cache_dir="cache", force=True, no_plugins=True)
    args.update(kwargs)
    if args.get("no_cache"):
        args.pop("cache_dir")
    sync_cmd.run(SimpleNamespace(**args))


def edit(wiki="wiki", text="Authored description."):
    page = Path(wiki) / "modules/app.md"
    original = page.read_text()
    first, rest = original.split("## Description\n", 1)
    _, tail = rest.split("\n## ", 1)
    page.write_text(first + "## Description\n\n" + text + "\n\n## " + tail)


@pytest.fixture(params=(("v1", "full"), ("packed-v4-deflate", "full"),
                        ("v1", "inventory"), ("packed-v4-deflate", "inventory")))
def primed(tmp_path, monkeypatch, request, prepared_workspace):
    storage_format, coverage = request.param
    if prepared_workspace.enabled:
        lease = prepared_workspace("sync-analysis-primer/v1/" + storage_format + "/" + coverage)
        monkeypatch.chdir(lease.root)
        lease.populate(lambda root: _prime(root, storage_format, coverage))
        if coverage == "inventory":
            monkeypatch.setattr(sync_analysis_cache, "MAX_CAPTURE_BYTES", lease.metadata["capture_limit"])
        return lease.root
    monkeypatch.chdir(tmp_path)
    _prime(tmp_path, storage_format, coverage, monkeypatch)
    return tmp_path


def _prime(tmp_path, storage_format, coverage, monkeypatch=None):
    capture_limit = None
    Path("src").mkdir()
    Path("src/app.py").write_text('class Item:\n    pass\ndef compute(value=3):\n    return value + 1\ndef run():\n    return compute()\n')
    bootstrap_cmd.run(SimpleNamespace(src_dir="src", wiki_dir="wiki", depth="full",
                                     overwrite=False, source_adapter=True, knowledge_format=storage_format))
    edit()
    sync()
    assert Path("cache", sync_analysis_cache.FILENAME).exists()
    if coverage == "inventory":
        data = Path("cache", sync_analysis_cache.FILENAME).read_bytes()
        capture_limit = len(data) - 1
        with patch.object(sync_analysis_cache, "MAX_CAPTURE_BYTES", len(data) - 1):
            edit(text="Prime qualified partial reuse.")
            sync()
        if monkeypatch is not None:
            monkeypatch.setattr(sync_analysis_cache, "MAX_CAPTURE_BYTES", len(data) - 1)
        assert json.loads(Path("cache", sync_analysis_cache.FILENAME).read_bytes())["coverage"] == "inventory"
    state = load_knowledge_state("wiki")
    assert state.knowledge is not None
    assert sync_analysis_cache.EXTENSION in state.knowledge.extensions
    return {"capture_limit": capture_limit}


def test_markdown_edit_reuses_static_inputs_but_completes_actual_commit(primed, monkeypatch, capsys):
    edit(text="Second authored description.")
    monkeypatch.setattr(sync_cmd, "_extract_current_inventory", lambda *a, **kw: pytest.fail("source extracted again"))
    monkeypatch.setattr(sync_cmd, "_prepare_sync_page_maps", lambda *a: pytest.fail("maps rebuilt"))
    coverage = json.loads(Path("cache", sync_analysis_cache.FILENAME).read_bytes())["coverage"]
    if coverage == "full":
        monkeypatch.setattr(sync_cmd, "_build_sync_graph_observations", lambda *a, **kw: pytest.fail("graph observations rebuilt"))
        monkeypatch.setattr(knowledge_generation, "materialize_typed_graph", lambda *a, **kw: pytest.fail("typed graph rebuilt"))
    sync()
    assert "reuse: hit" in capsys.readouterr().out
    assert "Second authored description." in Path("wiki/modules/app.md").read_text()
    state = load_knowledge_state("wiki")
    assert state.knowledge is not None
    assert build_report("wiki", "src", strict=True).passed


def test_cached_reanchor_matches_independent_full_builder(primed):
    shutil.copytree("wiki", "oracle")
    edit(text="Independent parity description.")
    edit("oracle", text="Independent parity description.")
    sync()
    sync("oracle", rebuild_knowledge=True)
    for name in (".llm-wiki-surface.json", ".llm-wiki-knowledge.json", ".llm-wiki-manifest.json"):
        assert Path("wiki", name).read_bytes() == Path("oracle", name).read_bytes()
    assert {p.relative_to("wiki"): p.read_bytes() for p in Path("wiki").rglob("*.md")} == {
        p.relative_to("oracle"): p.read_bytes() for p in Path("oracle").rglob("*.md")
    }


def test_sharded_capture_reuses_the_same_committed_payload(primed, monkeypatch, capsys):
    from llm_wiki_cli.services import sync_analysis_storage
    monkeypatch.setattr(sync_analysis_cache, "MAX_BYTES", 1024)
    edit(text="Publish a bounded sharded capture.")
    sync()
    catalog = json.loads(Path("cache", sync_analysis_cache.FILENAME).read_bytes())
    assert catalog["schema_version"] == sync_analysis_storage.SCHEMA
    state = load_knowledge_state("wiki")
    assert state.knowledge is not None
    assert catalog["payload_hash"] == state.knowledge.extensions[sync_analysis_cache.EXTENSION]["payload_hash"]
    edit(text="Reuse sharded captures after another prose edit.")
    monkeypatch.setattr(sync_cmd, "_extract_current_inventory", lambda *a, **kw: pytest.fail("sharded capture extracted again"))
    sync()
    assert "reuse: hit" in capsys.readouterr().out
    assert build_report("wiki", "src", strict=True).passed


@pytest.mark.parametrize(
    "knowledge_format,capture",
    [(None, "full"), ("v1", "full"), (None, "inventory"), (None, "sharded")],
    ids=["current", "legacy", "inventory-only", "sharded-analysis"],
)
def test_constraint_edit_is_stable_on_first_committed_analysis_reuse(
    tmp_path, monkeypatch, capsys, knowledge_format, capture,
):
    from llm_wiki_cli.services import sync_analysis_storage

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    subprocess.run(
        ["git", "init", "-q", "--initial-branch=codex/constraint-reuse"],
        check=True, capture_output=True, timeout=30,
    )
    source = Path("src/model.py")
    source.parent.mkdir()
    source.write_text(
        "raise RuntimeError('target must not execute')\n"
        "from pydantic import BaseModel, Field\n\n"
        "class Example(BaseModel):\n"
        "    name: str = Field(min_length=1, max_length=32)\n",
        encoding="utf-8",
    )
    api.bootstrap_wiki("src", "wiki", knowledge_format=knowledge_format)
    page = Path("wiki/entities/Example.md")
    page.write_text(page.read_text().replace(
        "_Auto-generated from `Example` in `model.py`._", "Keep this authored description."
    ))
    sync()
    cache = Path("cache", sync_analysis_cache.FILENAME)
    if capture == "inventory":
        monkeypatch.setattr(sync_analysis_cache, "MAX_CAPTURE_BYTES", cache.stat().st_size - 1)
    if capture == "sharded":
        monkeypatch.setattr(sync_analysis_cache, "MAX_BYTES", 1024)

    def wiki_snapshot():
        return {
            path.relative_to("wiki").as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in Path("wiki").rglob("*") if path.is_file()
        }

    for maximum in (64, 128):
        source.write_text(source.read_text().replace(
            f"max_length={32 if maximum == 64 else 64}", f"max_length={maximum}"
        ), encoding="utf-8")
        capsys.readouterr()
        sync()
        assert "inputs-changed" in capsys.readouterr().out
        assert f"max_length={maximum}" in page.read_text()
        assert "Keep this authored description." in page.read_text()
        payload = sync_analysis_storage.load(
            cache, root_limit=sync_analysis_cache.MAX_BYTES,
            total_limit=sync_analysis_cache.MAX_CAPTURE_BYTES,
        )
        assert payload["coverage"] == ("inventory" if capture == "inventory" else "full")
        if capture == "sharded":
            assert json.loads(cache.read_bytes())["schema_version"] == sync_analysis_storage.SCHEMA
        before = wiki_snapshot()
        with monkeypatch.context() as reused:
            reused.setattr(
                sync_cmd, "_extract_current_inventory",
                lambda *_a, **_kw: pytest.fail("unchanged source was extracted again"),
            )
            for _ in range(2):
                sync()
                output = capsys.readouterr().out
                assert "hit (committed-inputs-match)" in output
                assert "Wiki is up to date." in output
                assert wiki_snapshot() == before
        assert f"max_length={maximum}; min_length=1" in page.read_text()

    # A forced independent rebuild must agree with the committed-analysis path.
    before = wiki_snapshot()
    with patch.object(sync_cmd, "_extract_current_inventory", wraps=sync_cmd._extract_current_inventory) as extract:
        sync(rebuild_knowledge=True)
    assert extract.call_count == 1
    assert {path: value[0] for path, value in wiki_snapshot().items()} == {
        path: value[0] for path, value in before.items()
    }


@pytest.mark.parametrize("primed", [("packed-v4-deflate", "full")], indirect=True)
def test_corrupt_shard_falls_back_without_losing_prose(primed, monkeypatch):
    monkeypatch.setattr(sync_analysis_cache, "MAX_BYTES", 1024)
    edit(text="Publish capture before corruption.")
    sync()
    shard = next(Path("cache", sync_analysis_cache.FILENAME + ".objects").iterdir())
    shard.write_bytes(b"{}\n")
    edit(text="Preserve this prose during fallback.")
    with patch.object(sync_cmd, "_extract_current_inventory", wraps=sync_cmd._extract_current_inventory) as extract:
        sync()
    assert extract.call_count == 1
    assert "Preserve this prose during fallback." in Path("wiki/modules/app.md").read_text()
    assert build_report("wiki", "src", strict=True).passed


@pytest.mark.parametrize("primed", [("packed-v4-deflate", "full")], indirect=True)
def test_source_edit_reuses_other_files_authenticated_implementation(primed, monkeypatch):
    from llm_wiki_cli.extractors import python_extractor
    Path("src/other.py").write_text("def other():\n    return 1\n")
    sync()
    parsed = []
    original = python_extractor.ast.parse
    source = Path("src").resolve()
    def observe(content, filename="<unknown>", *args, **kwargs):
        if Path(filename).parent == source:
            parsed.append(Path(filename).name)
        return original(content, filename, *args, **kwargs)
    monkeypatch.setattr(python_extractor.ast, "parse", observe)
    Path("src/app.py").write_text(Path("src/app.py").read_text().replace("value + 1", "value + 2"))
    sync()
    assert parsed == ["app.py"]
    assert build_report("wiki", "src", strict=True).passed


@pytest.mark.parametrize("change", ["source", "addition", "deletion", "selection", "implementation", "schema", "analyzer", "plugin", "rebuild", "no-cache"])
def test_changed_invocation_inputs_cannot_reuse_analysis(primed, monkeypatch, change):
    options = {}
    if change == "source":
        Path("src/app.py").write_text("class Changed: pass\n")
    elif change == "addition":
        Path("src/new.py").write_text("class New: pass\n")
    elif change == "deletion":
        Path("src/app.py").unlink()
    elif change == "selection":
        Path("src/.llm-wiki").mkdir()
        Path("src/.llm-wiki/source-selection.json").write_text(json.dumps({
            "schema_version": "llm-wiki-source-selection/v1", "include": ["app.py"], "exclude": [],
        }))
    elif change == "implementation":
        monkeypatch.setattr(sync_analysis_cache, "implementation_hash", lambda: "sha256:" + "1" * 64)
    elif change == "schema":
        monkeypatch.setattr(sync_analysis_cache, "SCHEMA", "future-schema")
    elif change == "analyzer":
        monkeypatch.setattr(sync_analysis_cache, "capture_analysis", lambda *a, **kw: {})
    elif change == "plugin":
        Path(".llm-wiki").mkdir()
        Path(".llm-wiki/plugins.lock.json").write_text("{}")
    elif change == "rebuild":
        options["rebuild_knowledge"] = True
    else:
        options["no_cache"] = True
    reached = []
    def fresh(*a, **kw):
        reached.append(True)
        raise RuntimeError("fresh extraction required")
    monkeypatch.setattr(sync_cmd, "_extract_current_inventory", fresh)
    with pytest.raises((RuntimeError, SystemExit)):
        sync(**options)
    assert reached or change == "selection"  # Persisted selection may reject before extraction.


@pytest.mark.parametrize("change", ["missing", "truncated", "forged", "redirected", "deep-nesting", "decoder-recursion"])
def test_missing_or_corrupted_cache_is_only_a_fallback(primed, monkeypatch, capsys, change):
    path = Path("cache", sync_analysis_cache.FILENAME)
    if change == "missing":
        path.unlink()
    elif change == "truncated":
        path.write_text("{")
    elif change in {"deep-nesting", "decoder-recursion"}:
        path.write_text("[" * 2000 + "0" + "]" * 2000)
        if change == "decoder-recursion":
            malformed = path.read_bytes()
            decode = json.loads
            def bounded_decode(data, *args, **kwargs):
                if data == malformed:
                    raise RecursionError("JSON decoder nesting limit reached")
                return decode(data, *args, **kwargs)
            monkeypatch.setattr(json, "loads", bounded_decode)
    elif change == "forged":
        data = json.loads(path.read_text())
        data["inventory"]["app.py"]["functions"][0]["name"] = "invented"
        path.write_text(json.dumps(data))
    else:
        original = path.read_bytes()
        path.unlink()
        Path("elsewhere.json").write_bytes(original)
        path.symlink_to(Path("../elsewhere.json"))
    edit(text="Fallback still preserves prose.")
    with patch.object(sync_cmd, "_extract_current_inventory", wraps=sync_cmd._extract_current_inventory) as extract:
        sync()
    assert extract.call_count == 1
    if change == "decoder-recursion":
        assert "reuse: miss (cache-unavailable-or-corrupt)" in capsys.readouterr().out
    assert "Fallback still preserves prose." in Path("wiki/modules/app.md").read_text()
    assert load_knowledge_state("wiki").knowledge is not None


@pytest.mark.parametrize("change", ["missing", "generated-drift"])
def test_page_recovery_and_generated_ownership_still_run(primed, change):
    page = Path("wiki/modules/app.md")
    if change == "missing":
        page.unlink()
    else:
        page.write_text(page.read_text().replace("| `compute` |", "| `invented` |"))
    with patch.object(sync_cmd, "_extract_current_inventory", wraps=sync_cmd._extract_current_inventory) as extract:
        sync()
    if change == "missing":
        assert "| `compute` |" in page.read_text()
    else:
        assert extract.call_count == 1  # Generated drift cannot use the cache shortcut.
    assert load_knowledge_state("wiki").knowledge is not None


def test_concurrent_source_mutation_aborts_cached_run(primed, monkeypatch):
    edit(text="Pending semantic edit.")
    marker = Path("wiki/.llm-wiki-manifest.json").read_bytes()
    original = sync_analysis_cache.inventory_result
    def changing(*args):
        result = original(*args)
        Path("src/app.py").write_text("class Raced: pass\n")
        return result
    monkeypatch.setattr(sync_analysis_cache, "inventory_result", changing)
    with pytest.raises((ValueError, SystemExit)):
        sync()
    assert Path("wiki/.llm-wiki-manifest.json").read_bytes() == marker


@pytest.mark.parametrize("change", ["wiki", "provider"])
def test_concurrent_wiki_or_provider_mutation_aborts_cached_run(primed, monkeypatch, change):
    edit(text="Pending authored text.")
    marker = Path("wiki/.llm-wiki-manifest.json").read_bytes()
    original = sync_analysis_cache.inventory_result
    def changing(*args):
        result = original(*args)
        if change == "wiki":
            Path("wiki/modules/app.md").write_text("Concurrent wiki replacement\n")
        else:
            monkeypatch.setattr(sync_analysis_cache, "implementation_hash", lambda: "sha256:" + "2" * 64)
        return result
    monkeypatch.setattr(sync_analysis_cache, "inventory_result", changing)
    with pytest.raises((ValueError, SystemExit)):
        sync()
    assert Path("wiki/.llm-wiki-manifest.json").read_bytes() == marker


def test_interruption_does_not_replace_a_required_write_with_cached_success(primed, monkeypatch):
    edit(text="Retain interrupted authored edit.")
    cache = Path("cache", sync_analysis_cache.FILENAME)
    before = (cache.read_bytes(), cache.stat().st_mtime_ns)
    marker = Path("wiki/.llm-wiki-manifest.json").read_bytes()
    with monkeypatch.context() as failing:
        failing.setattr(sync_cmd, "finalize_runtime_knowledge", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("interrupted")))
        with pytest.raises(RuntimeError, match="interrupted"):
            sync()
    assert (cache.read_bytes(), cache.stat().st_mtime_ns) == before
    assert Path("wiki/.llm-wiki-manifest.json").read_bytes() == marker
    sync()
    assert Path("wiki/.llm-wiki-manifest.json").read_bytes() != marker
    assert build_report("wiki", "src", strict=True).passed


@pytest.mark.parametrize("artifact", [".llm-wiki-surface.json", ".llm-wiki-knowledge.json", ".llm-wiki-manifest.json"])
def test_corrupt_commit_cannot_authorize_analysis_reuse(primed, monkeypatch, artifact):
    Path("wiki", artifact).write_text("{}")
    hits = []
    original = sync_analysis_cache.inventory_result
    def restored(*a):
        hits.append(True)
        return original(*a)
    monkeypatch.setattr(sync_analysis_cache, "inventory_result", restored)
    try:
        sync()
    except (ValueError, SystemExit):
        pass
    assert hits == []


def test_strict_readers_still_reject_actual_source_drift(primed):
    Path("src/app.py").write_text("class Changed: pass\n")
    assert not build_report("wiki", "src", strict=True).passed
    result = subprocess.run([sys.executable, "-m", "llm_wiki_cli.cli", "ci-check",
                             "--wiki-dir", "wiki", "--src-dir", "src", "--no-report",
                             "--format", "json", "--cache-dir", "cache"], capture_output=True, text=True)
    assert result.returncode != 0
    assert not json.loads(result.stdout)["ok"]


def test_oversized_capture_still_completes_required_writes(primed, monkeypatch, capsys):
    edit(text="Oversized cache must not prevent the owning commit.")
    marker = Path("wiki/.llm-wiki-manifest.json").read_bytes()
    monkeypatch.setattr(sync_analysis_cache, "MAX_CAPTURE_BYTES", 128)
    sync()
    assert "skipped (payload-over-budget)" in capsys.readouterr().out
    assert Path("wiki/.llm-wiki-manifest.json").read_bytes() != marker
    assert load_knowledge_state("wiki").knowledge is not None
    assert build_report("wiki", "src", strict=True).passed


@pytest.mark.parametrize("read_mode", ["native", "stream"])
def test_oversized_cache_rejected_before_content_read(primed, monkeypatch, read_mode):
    cache = Path("cache", sync_analysis_cache.FILENAME)
    with cache.open("wb") as handle:
        handle.truncate(sync_analysis_cache.MAX_BYTES + 1)
    edit(text="Oversized file requires ordinary generation.")
    from llm_wiki_engine import knowledge_storage_io
    import os
    identity = cache.stat()
    def is_oversized_cache(fd):
        current = os.fstat(fd)
        return (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino)

    if read_mode == "stream":
        monkeypatch.delattr(knowledge_storage_io.os, "pread", raising=False)
    if hasattr(os, "pread"):
        original = os.pread
        def guarded(fd, *args):
            if is_oversized_cache(fd):
                pytest.fail("oversized cache contents were read")
            return original(fd, *args)
        monkeypatch.setattr(knowledge_storage_io.os, "pread", guarded)

    class UnreadableCacheStream:
        def __init__(self, stream):
            self.stream = stream

        def __getattr__(self, name):
            return getattr(self.stream, name)

        def __enter__(self):
            self.stream.__enter__()
            return self

        def __exit__(self, *args):
            return self.stream.__exit__(*args)

        def read(self, *args):
            pytest.fail("oversized cache contents were read")

    fdopen = os.fdopen
    def guard_stream(fd, *args, **kwargs):
        stream = fdopen(fd, *args, **kwargs)
        return UnreadableCacheStream(stream) if is_oversized_cache(fd) else stream
    monkeypatch.setattr(knowledge_storage_io.os, "fdopen", guard_stream)
    with patch.object(sync_cmd, "_extract_current_inventory", wraps=sync_cmd._extract_current_inventory) as extract:
        sync()
    assert extract.call_count == 1
    assert build_report("wiki", "src", strict=True).passed


def test_unchanged_fast_path_explains_capture_skip(primed, capsys):
    sync()
    assert "capture: skipped (unchanged-knowledge)" in capsys.readouterr().out


def test_unchanged_snapshot_does_not_add_commitment_to_warm_cache(primed, capsys):
    sync(no_cache=True, rebuild_knowledge=True)
    state = load_knowledge_state('wiki')
    assert state.knowledge is not None
    assert sync_analysis_cache.EXTENSION not in state.knowledge.extensions
    sync(rebuild_knowledge=True)
    assert 'capture: skipped (unchanged-snapshot)' in capsys.readouterr().out
    final = load_knowledge_state('wiki').knowledge
    assert final is not None
    assert sync_analysis_cache.EXTENSION not in final.extensions


@pytest.mark.parametrize("primed", [("v1", "inventory"), ("packed-v4-deflate", "inventory")], indirect=True)
def test_partial_reuse_rebuilds_graph_with_exact_sidecars(primed, monkeypatch, capsys):
    data = json.loads(Path('cache', sync_analysis_cache.FILENAME).read_bytes())
    assert data['coverage'] == 'inventory'
    assert data['graph_observations'] is None
    assert data['data_effect_observations'] is not None
    assert data['import_observations'] is not None
    edit(text='Partial capture retains independent graph generation.')
    monkeypatch.setattr(sync_cmd, '_extract_current_inventory', lambda *a, **kw: pytest.fail('source extracted'))
    original = sync_cmd._build_sync_graph_observations
    seen = []
    def builder(*a, **kw):
        assert kw['data_effect_observations'] == data['data_effect_observations']
        assert kw['import_observations'] == data['import_observations']
        seen.append(True)
        return original(*a, **kw)
    monkeypatch.setattr(sync_cmd, '_build_sync_graph_observations', builder)
    with patch.object(knowledge_generation, 'materialize_typed_graph', wraps=knowledge_generation.materialize_typed_graph) as materialize:
        sync()
    # Source analysis runs once. Each isolated storage plan materializes
    # its graph from those same observations and page coordinates.
    assert seen == [True]
    preflight, live = materialize.call_args_list
    assert preflight == live
    output = capsys.readouterr().out
    assert 'coverage=inventory' in output
    assert 'Sync graph reuse: miss (inventory-only-capture)' in output
    assert build_report('wiki', 'src', strict=True).passed


def test_predecessor_schema_is_a_fallback(primed, monkeypatch):
    path = Path('cache', sync_analysis_cache.FILENAME)
    data = json.loads(path.read_bytes())
    data['schema_version'] = 'llm-wiki-sync-analysis/v1'
    path.write_text(json.dumps(data, separators=(',', ':')))
    edit(text='Predecessor representation requires ordinary generation.')
    with patch.object(sync_cmd, '_extract_current_inventory', wraps=sync_cmd._extract_current_inventory) as extract:
        sync()
    assert extract.call_count == 1
    assert build_report('wiki', 'src', strict=True).passed


def test_detector_change_rebuild_keeps_extraction_sidecars(primed, monkeypatch):
    data = json.loads(Path('cache', sync_analysis_cache.FILENAME).read_bytes())
    original_contracts = sync_cmd._linked_api_contracts
    def changed(*args):
        return {**original_contracts(*args), 'detector_variant': True}
    monkeypatch.setattr(sync_cmd, '_linked_api_contracts', changed)
    original_graph = sync_cmd._build_sync_graph_observations
    seen = []
    def rebuilt(*args, **kwargs):
        assert kwargs['data_effect_observations'] == data['data_effect_observations']
        assert kwargs['import_observations'] == data['import_observations']
        seen.append(True)
        return original_graph(*args, **kwargs)
    monkeypatch.setattr(sync_cmd, '_build_sync_graph_observations', rebuilt)
    edit(text='Detector changes retain original extraction evidence.')
    sync()
    assert seen
    assert load_knowledge_state('wiki').knowledge is not None


def test_committed_analysis_does_not_depend_on_the_checkout_path(tmp_path, monkeypatch):
    first, second = tmp_path / "first", tmp_path / "elsewhere/second-checkout"
    first.mkdir()
    monkeypatch.chdir(first)
    _prime(first, "packed-v4-deflate", "full")
    sync(rebuild_knowledge=True)
    shutil.copytree(first, second)

    def commitment():
        knowledge = load_knowledge_state("wiki").knowledge
        assert knowledge is not None
        return knowledge.extensions[sync_analysis_cache.EXTENSION]

    recorded = commitment()
    monkeypatch.chdir(second)
    sync(rebuild_knowledge=True)

    assert commitment() == recorded
    payload = Path("cache", sync_analysis_cache.FILENAME).read_text(encoding="utf-8")
    assert str(first) not in payload and str(second) not in payload

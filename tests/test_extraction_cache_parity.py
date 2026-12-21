"""Analysis is the same whether a file was extracted now or served from the cache."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from llm_wiki_cli import cli
from llm_wiki_cli.commands.extract_cmd import get_inventory_result
from llm_wiki_cli.services import sync_analysis_cache, sync_runtime
from llm_wiki_cli.services.api_contracts import build_static_api_contracts
from llm_wiki_cli.services.inventory_cache import (
    InventoryCacheOptions,
    cache_representation,
    format_cache_stats,
    is_valid_cache_entry,
    make_cache_entry,
)
from llm_wiki_cli.services.source_snapshot import build_source_snapshot
from llm_wiki_engine.io import write_json_atomic
from llm_wiki_engine.knowledge_loader import load_knowledge_state

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
APPLICATION = (
    "from fastapi import FastAPI\n\n"
    "def dep():\n    return 1\n\n"
    "app = FastAPI(version=dep(), title=dep(), description=dep(), debug=dep())\n"
)


def _ordered(value) -> str:
    """Serialize without sorting, so a difference in mapping order is visible."""
    return json.dumps(value, ensure_ascii=True)


def _project(tmp_path: Path) -> Path:
    source = tmp_path / "project"
    (source / "src").mkdir(parents=True)
    (source / "src" / "app.py").write_text(APPLICATION, encoding="utf-8")
    (source / "src" / "other.py").write_text("def helper():\n    return 1\n", encoding="utf-8")
    return source


def _extract(source: Path, options: InventoryCacheOptions | None):
    return get_inventory_result(
        source,
        deep=True,
        include_plugins=False,
        cache_options=options,
        capture_data_effect_observations=True,
        capture_import_observations=True,
    )


def _fresh_and_cached(source: Path, cache_dir: Path):
    fresh = _extract(source, InventoryCacheOptions(enabled=False))
    options = InventoryCacheOptions(enabled=True, cache_dir=str(cache_dir))
    _extract(source, options)
    cached = _extract(source, options)
    assert cached.cache_stats is not None and cached.cache_stats.status == "hit"
    assert cached.cache_stats.fresh_extracted == 0
    return fresh, cached


def test_cache_representation_is_what_the_cache_file_returns(tmp_path):
    entry = {
        "zeta": [{"b": 1, "a": (1, 2)}],
        "alpha": {"second": None, "first": {"y": "é", "x": 1.5}},
    }
    path = write_json_atomic(tmp_path / "cache.json", entry)

    served = json.loads(path.read_text(encoding="utf-8"))

    assert _ordered(cache_representation(entry)) == _ordered(served)
    assert list(cache_representation(entry)) == ["alpha", "zeta"]


def test_fresh_inventory_matches_cache_served_inventory_in_order(tmp_path):
    fresh, cached = _fresh_and_cached(_project(tmp_path), tmp_path / "cache")

    assert _ordered(fresh.inventory) == _ordered(cached.inventory)
    assert _ordered(fresh.data_effect_observations) == _ordered(cached.data_effect_observations)
    assert _ordered(fresh.import_observations) == _ordered(cached.import_observations)


def test_matching_source_hash_only_authorizes_file_local_entries(tmp_path):
    paths = {"app.ts", "app.tsx", "app.js", "app.jsx", "app.mjs", "app.cjs", "app.rs", "app.py", "app.go"}
    for path in paths:
        (tmp_path / path).write_text("// source\n", encoding="utf-8")
    snapshot = build_source_snapshot(tmp_path)
    reusable = set()
    examined = set()
    for sources in snapshot.files_by_language.values():
        for source in sources:
            examined.add(source.rel_path)
            digest = snapshot.captured_content_hashes[source.rel_path]
            old_entry = make_cache_entry(source, digest, {"classes": [], "functions": []})
            if is_valid_cache_entry(old_entry, source, digest):
                reusable.add(source.rel_path)
    assert examined == paths
    assert reusable == {"app.go", "app.py"}


def assert_fresh_scope(source: Path, cache: Path, language: str, helpers: str | None):
    """Compare the real helper in its owner lane with per-file caching on and off."""
    def read(enabled):
        result = get_inventory_result(
            source, deep=True, include_plugins=False, helper_cache_dir=helpers,
            cache_options=InventoryCacheOptions(enabled=enabled, cache_dir=str(cache)),
        )
        assert not result.failed
        return result

    cached = read(True)
    fresh = read(False)
    assert cached.statuses[language] == fresh.statuses[language]
    assert cached.inventory == fresh.inventory
    assert cached.extraction_cache_hashes == fresh.extraction_cache_hashes
    stats = cached.cache_stats
    assert stats is not None and stats.enabled and stats.hits == 0
    assert stats.fresh_extracted == cached.statuses[language].files_found > 0
    assert language in cached.extraction_job_plan.parallel_plan_ids
    assert "prepared helper artifacts" in "\n".join(format_cache_stats(stats))
    return cached


def test_api_contract_analysis_does_not_depend_on_the_cache(tmp_path):
    fresh, cached = _fresh_and_cached(_project(tmp_path), tmp_path / "cache")

    fresh_contracts = build_static_api_contracts(fresh.inventory)
    cached_contracts = build_static_api_contracts(cached.inventory)

    unknowns = [row["field"] for row in fresh_contracts["applications"][0]["unknowns"]]
    assert len(unknowns) == 4
    assert _ordered(fresh_contracts) == _ordered(cached_contracts)


@pytest.mark.parametrize("example", ["python-basic", "fastapi-contracts", "native-knowledge"])
def test_example_project_analysis_does_not_depend_on_the_cache(tmp_path, example):
    source = tmp_path / "project"
    shutil.copytree(EXAMPLES / example, source)

    fresh, cached = _fresh_and_cached(source, tmp_path / "cache")

    assert fresh.inventory
    assert _ordered(fresh.inventory) == _ordered(cached.inventory)
    assert _ordered(build_static_api_contracts(fresh.inventory)) == _ordered(
        build_static_api_contracts(cached.inventory)
    )


def _run(monkeypatch, *arguments: str) -> None:
    monkeypatch.setattr(sys, "argv", ["llm-wiki", *arguments])
    try:
        cli.main()
    except SystemExit as exc:
        assert exc.code in (0, None)


def test_preview_and_owning_sync_plan_the_same_analysis_commitment(tmp_path, monkeypatch):
    source = _project(tmp_path)
    subprocess.run(["git", "init", "--quiet"], cwd=source, check=True)
    monkeypatch.chdir(source)
    _run(monkeypatch, "bootstrap", "--src-dir", ".", "--wiki-dir", "wiki", "--api-contracts")
    with (source / "src" / "app.py").open("a", encoding="utf-8") as stream:
        stream.write("# changed\n")
    _run(monkeypatch, "sync", "--src-dir", ".", "--wiki-dir", "wiki")
    with (source / "src" / "other.py").open("a", encoding="utf-8") as stream:
        stream.write("# changed\n")

    planned = []
    original = sync_runtime.finalize_runtime_knowledge

    def record(inputs, *, dry_run=False, **kwargs):
        assert inputs.sync_analysis_commitment is not None
        planned.append((dry_run, inputs.sync_analysis_commitment))
        return original(inputs, dry_run=dry_run, **kwargs)

    monkeypatch.setattr(sync_runtime, "finalize_runtime_knowledge", record)
    _run(monkeypatch, "sync", "--dry-run", "--src-dir", ".", "--wiki-dir", "wiki")
    (preview,) = planned
    planned.clear()
    _run(monkeypatch, "sync", "--src-dir", ".", "--wiki-dir", "wiki")

    # The writer must preflight the same commitment before publishing it.
    knowledge = load_knowledge_state(source / "wiki").knowledge
    assert knowledge is not None
    committed = knowledge.extensions[sync_analysis_cache.EXTENSION]
    assert committed["payload_hash"]
    assert preview == (True, committed)
    assert planned == [(True, committed), (False, committed)]

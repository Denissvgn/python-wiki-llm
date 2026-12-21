"""Capacity decisions use the whole writer proposal, including recovery data."""

from __future__ import annotations

from dataclasses import replace
import json
import shutil
from types import SimpleNamespace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import sync_analysis_cache
from llm_wiki_cli.services.source_snapshot import build_source_snapshot
from llm_wiki_cli.services.sync_runtime import SyncAborted
from llm_wiki_engine import knowledge_packs, knowledge_storage as storage
from llm_wiki_engine import maintenance_recovery, sync_recovery as recovery
from llm_wiki_engine.io import write_bytes_atomic
from llm_wiki_engine.knowledge_storage_lifecycle import _committed_inputs
from llm_wiki_engine.maintenance_protocol import snapshot_wiki
from tests.knowledge_fixtures import one_module_two_entities_fixture
from tests.test_sync_page_transitions import _sync


def _proposal(tmp_path, sources=1):
    source, live, staged = (tmp_path / name for name in ("src", "live", "staged"))
    source.mkdir()
    live.mkdir()
    (live / "existing.md").write_bytes(b"old")
    shutil.copytree(live, staged)
    return live, staged, replace(
        build_source_snapshot(source),
        selected_regular_paths=frozenset(f"module{i}.py" for i in range(sources)),
    )


def test_one_new_page_uses_real_source_baseline_only_for_new_writes(tmp_path):
    live, staged, snapshot = _proposal(tmp_path, 10_000)
    with recovery.preflight_sync_pages(live, staged, snapshot, None):
        write_bytes_atomic(staged / "admitted.md", b"one")
    snapshot = replace(snapshot, selected_regular_paths=snapshot.selected_regular_paths | {"extra.py"})
    with recovery.preflight_sync_pages(live, staged, snapshot, None):
        write_bytes_atomic(staged / "existing.md", b"edited")
    with pytest.raises(recovery.SyncRecoveryError, match="source_paths.*10001.*10000.*retry"):
        with recovery.preflight_sync_pages(live, staged, snapshot, None):
            write_bytes_atomic(staged / "blocked.md", b"one")
    assert snapshot_wiki(live) == {"existing.md": b"old"}
    assert not (staged / "blocked.md").exists()


@pytest.mark.parametrize("quantity", ["single", "total", "journal"])
def test_new_page_proposal_measures_intermediate_writes(tmp_path, monkeypatch, quantity):
    live, staged, snapshot = _proposal(tmp_path)
    if quantity == "single":
        monkeypatch.setattr(recovery, "MAX_FILE", 1024)
        match = "postimage.*1025.*1024"
    elif quantity == "total":
        monkeypatch.setattr(recovery, "MAX_BYTES", 1025)
        match = "total.*1026.*1025"
    else:
        monkeypatch.setattr(recovery, "MAX_FILE", 500)
        match = "journal.*500"
    with pytest.raises(recovery.SyncRecoveryError, match=match):
        with recovery.preflight_sync_pages(live, staged, snapshot, None):
            write_bytes_atomic(staged / "new.md", b"x" * (1025 if quantity != "journal" else 1))
            write_bytes_atomic(staged / "new.md", b"y")
    assert snapshot_wiki(live) == {"existing.md": b"old"}


def test_preflight_does_not_create_private_journal(tmp_path, monkeypatch):
    live, staged, snapshot = _proposal(tmp_path)
    monkeypatch.setattr(recovery.NewPageJournal, "_persist", lambda *_: pytest.fail("live journal"))
    with recovery.preflight_sync_pages(live, staged, snapshot, None):
        write_bytes_atomic(staged / "added.md", b"new")
    assert snapshot_wiki(live) == {"existing.md": b"old"}


def test_staging_space_is_checked_before_copy_at_byte_boundary(tmp_path, monkeypatch):
    live, staged, _ = _proposal(tmp_path)
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=3))
    recovery.check_staging_space(live, staged)
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=2))
    with pytest.raises(recovery.SyncRecoveryError, match="scratch.*3.*2.*retry"):
        recovery.check_staging_space(live, staged)


def _project(tmp_path, monkeypatch, layout):
    monkeypatch.chdir(tmp_path)
    source, wiki = tmp_path / "source", tmp_path / "wiki"
    source.mkdir()
    (source / "existing.py").write_text("class Existing:\n    pass\n")
    api.bootstrap_wiki(source, wiki, knowledge_format=layout, skip_flows=True, skip_workflows=True)
    (source / "existing.py").write_text("class Existing:\n    def added(self):\n        return 2\n")
    (source / "new.py").write_text("class New:\n    pass\n")
    return source, wiki


@pytest.mark.parametrize("layout", ["v1", "packed-v4-deflate"])
def test_force_and_preview_reject_journal_before_any_page_write(tmp_path, monkeypatch, capsys, layout):
    source, wiki = _project(tmp_path, monkeypatch, layout)
    before = snapshot_wiki(wiki)
    store = tmp_path / ".llm-wiki-maintenance-recovery"
    prior = snapshot_wiki(store)
    with monkeypatch.context() as patch:
        patch.setattr(recovery, "MAX_BYTES", 1)
        for dry_run in (True, False):
            with pytest.raises(SyncAborted) as error:
                _sync(wiki, src_dir=str(source), dry_run=dry_run, force=not dry_run)
            assert error.value.code == 2
            assert snapshot_wiki(wiki) == before
            assert snapshot_wiki(store) == prior
            assert "total" in capsys.readouterr().err
    _sync(wiki, src_dir=str(source), force=True)
    _committed_inputs(wiki)
    assert (wiki / "entities/New.md").is_file()


def test_optional_capture_overflow_does_not_block_durable_publication(tmp_path, monkeypatch, capsys):
    source, wiki = _project(tmp_path, monkeypatch, "packed-v4-deflate")
    monkeypatch.setattr(sync_analysis_cache, "MAX_CAPTURE_BYTES", 1)
    _sync(wiki, src_dir=str(source), force=True, cache_dir=str(tmp_path / "cache"))
    assert "skipped (payload-over-budget)" in capsys.readouterr().out
    state, _, _ = _committed_inputs(wiki)
    assert state.knowledge is not None
    assert sync_analysis_cache.EXTENSION not in state.knowledge.extensions
    assert (wiki / "entities/New.md").is_file()


def test_oversize_compressible_object_reports_expanded_size_and_remedy():
    payload = {"collection": "concepts", "prefix": "a", "data": "A" * storage.MAX_OBJECT_BYTES}
    size = len(storage.canonical_bytes(payload))
    with pytest.raises(storage.KnowledgeStorageError, match=f"{size}.*{storage.MAX_OBJECT_BYTES}.*review"):
        storage._TreeBuilder(storage.TARGET_OBJECT_BYTES).emit(payload, 1)


def test_distinct_pages_and_each_postimage_at_real_limits(tmp_path):
    live, _, snapshot = _proposal(tmp_path)
    journal = recovery.NewPageJournal(live, snapshot)
    for index in range(10_000):
        journal._record_page(f"new{index}.md", b"")
    journal._record_page("new0.md", b"")
    with pytest.raises(recovery.SyncRecoveryError, match="distinct new pages.*10001.*10000"):
        journal._record_page("extra.md", b"")
    page = b"x" * (8 * 1024 * 1024)
    for _ in range(8):
        journal._record_page("new0.md", page)
    with pytest.raises(recovery.SyncRecoveryError, match="total postimage bytes.*67108865.*67108864"):
        journal._record_page("new0.md", b"x")
    with pytest.raises(recovery.SyncRecoveryError, match="postimage bytes.*8388609.*8388608"):
        journal._record_page("new0.md", page + b"x")


def test_reserved_journal_bytes_include_multibyte_names_and_all_identity_rows(tmp_path, monkeypatch):
    live, staged, snapshot = _proposal(tmp_path)
    with recovery.preflight_sync_pages(live, staged, snapshot, None) as observer:
        for name in ("alpha.md", "alpha.md", "módulo.md"):
            observer.before_write(staged / name, b"value")
            assert observer.journal_bytes == len(storage.canonical_bytes(observer.journal.record))
        size = observer.journal_bytes
    for limit in (size, size - 1):
        monkeypatch.setattr(recovery, "MAX_FILE", limit)
        with recovery.preflight_sync_pages(live, staged, snapshot, None) as observer:
            for _ in range(2):
                observer.before_write(staged / "alpha.md", b"value")
            if limit == size:
                observer.before_write(staged / "módulo.md", b"value")
            else:
                with pytest.raises(recovery.SyncRecoveryError, match=f"journal.*{size}.*{limit}"):
                    observer.before_write(staged / "módulo.md", b"value")


def test_small_deflate_pack_can_exceed_expanded_record_limit():
    logical = json.loads(one_module_two_entities_fixture().knowledge_bytes)
    logical.setdefault("extensions", {})["example/text"] = "A" * 100_000
    plan = knowledge_packs.build_packed_store(logical, compression="deflate")
    assert sum(map(len, plan.objects.values())) < 50_000

    def read(maximum):
        reader = knowledge_packs.PackedKnowledgeStoreReader(
            plan.root_bytes, lambda name, _: plan.objects[name], max_expanded_bytes=maximum,
        )
        reader.materialize()
        return reader.expanded_bytes

    size = read(storage.MAX_EXPANDED_BYTES)
    assert size > 100_000 and read(size) == size
    with pytest.raises(storage.KnowledgeStorageError, match=f"expanded.*{size}.*{size - 1}.*review") as error:
        read(size - 1)
    assert error.value.code == "storage-budget-exhausted"


def test_recovery_capacity_charges_shared_disk_once_for_combined_writes(tmp_path, monkeypatch):
    first, second = tmp_path / "live", tmp_path / "missing" / "recovery"
    first.mkdir()
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=100))
    recovery._check_space((first, 60), (second, 40))
    with pytest.raises(recovery.SyncRecoveryError, match="scratch.*101.*100"):
        recovery._check_space((first, 60), (second, 41))
    assert not second.parent.exists()


def test_staged_corruption_refused_even_when_optional_cache_cannot_fit(tmp_path, monkeypatch, capsys):
    from llm_wiki_engine import knowledge_storage_lifecycle as lifecycle

    source, wiki = _project(tmp_path, monkeypatch, "packed-v4-deflate")
    monkeypatch.setattr(sync_analysis_cache, "MAX_CAPTURE_BYTES", 1)
    original = snapshot_wiki(wiki)
    intercepted = []

    def damaged(staged):
        assert staged.resolve() != wiki.resolve()
        path = next(path for path in staged.rglob("*.zip") if path.relative_to(staged).as_posix() not in original)
        path.write_bytes(b"damage")
        intercepted.append(staged)
        return _committed_inputs(staged)

    with monkeypatch.context() as patch:
        patch.setattr(lifecycle, "_committed_inputs", damaged)
        with pytest.raises(SyncAborted):
            _sync(wiki, src_dir=str(source), force=True, cache_dir=str(tmp_path / "cache"))
    assert "Proposed native storage failed verification" in capsys.readouterr().err
    assert len(intercepted) == 1 and not intercepted[0].exists()
    assert snapshot_wiki(wiki) == original
    _sync(wiki, src_dir=str(source), force=True)
    _committed_inputs(wiki)


def test_only_committed_catalog_overflows_file_count_admission(tmp_path, monkeypatch, capsys):
    source, wiki = _project(tmp_path, monkeypatch, "packed-v4-deflate")
    api.adopt_maintenance(str(source), str(wiki), recovery_dir=tmp_path / "adoption")
    original = snapshot_wiki(wiki)
    store = tmp_path / ".llm-wiki-maintenance-recovery"
    before = snapshot_wiki(store)
    with monkeypatch.context() as patch:
        patch.setattr(maintenance_recovery, "_MAX_FILES", len(original))
        with pytest.raises(SyncAborted):
            _sync(wiki, src_dir=str(source), force=True)
        diagnostic = capsys.readouterr().err
        assert "committed recovery catalog requires" in diagnostic
        assert f"{len(original)}-file limit" in diagnostic
    assert snapshot_wiki(wiki) == original and snapshot_wiki(store) == before
    _sync(wiki, src_dir=str(source), force=True)
    _committed_inputs(wiki)


def test_staged_copy_cannot_shrink_original_recovery_catalog(tmp_path, monkeypatch, capsys):
    source, wiki = _project(tmp_path, monkeypatch, "packed-v4-deflate")
    api.adopt_maintenance(str(source), str(wiki), recovery_dir=tmp_path / "adoption")
    (wiki / "preserve.txt").write_bytes(b"important")
    original = snapshot_wiki(wiki)
    store = tmp_path / ".llm-wiki-maintenance-recovery"
    before = snapshot_wiki(store)
    copy = shutil.copytree

    def incomplete_copy(root, destination, *args, **kwargs):
        result = copy(root, destination, *args, **kwargs)
        if root == wiki:
            (destination / "preserve.txt").unlink()
        return result

    monkeypatch.setattr(shutil, "copytree", incomplete_copy)
    with pytest.raises(SyncAborted):
        _sync(wiki, src_dir=str(source), force=True)
    assert "Wiki changed outside" in capsys.readouterr().err
    assert snapshot_wiki(wiki) == original and snapshot_wiki(store) == before


def test_interrupted_after_validating_proposal_before_commit_cleanly_retries(tmp_path, monkeypatch):
    source, wiki = _project(tmp_path, monkeypatch, "packed-v4-deflate")
    api.adopt_maintenance(str(source), str(wiki), recovery_dir=tmp_path / "adoption")
    original = snapshot_wiki(wiki)
    store = tmp_path / ".llm-wiki-maintenance-recovery"
    before = snapshot_wiki(store)
    validate = recovery.check_sync_capacity
    staged_roots = []
    proposals = []

    def interrupted(live, staged, plan, ledger):
        result = validate(live, staged, plan, ledger)
        staged_roots.append(staged)
        proposals.append(snapshot_wiki(staged))
        if len(proposals) == 1:
            raise KeyboardInterrupt
        return result

    monkeypatch.setattr(recovery, "check_sync_capacity", interrupted)
    with pytest.raises(KeyboardInterrupt):
        _sync(wiki, src_dir=str(source), force=True)
    assert len(staged_roots) == 1 and not staged_roots[0].exists()
    assert snapshot_wiki(wiki) == original and snapshot_wiki(store) == before
    _sync(wiki, src_dir=str(source), force=True)
    aborted, retry = proposals
    # Each independent attempt allocates fresh maintenance record IDs. The
    # complete machine state must match the successful attempt's own preview.
    assert snapshot_wiki(wiki) == retry
    assert {k: v for k, v in aborted.items() if k.endswith(".md")} == {
        k: v for k, v in retry.items() if k.endswith(".md")
    }


def test_catalog_inventory_and_byte_limits_are_independent(tmp_path):
    from llm_wiki_engine.maintenance_protocol import MaintenanceProtocolError
    from llm_wiki_engine.maintenance_state import new_identity

    marker = {
        "schema_version": "llm-wiki-maintenance-adoption/v1",
        "adoption_id": new_identity(), "min_manifest_version": 7,
        "features": {"implementation_evidence": 1, "maintenance_state": 1, "ordinary_acknowledgment": 1},
    }
    entry = {"hash": storage.digest(b""), "bytes": 0}
    entries = {f"x{i}": entry for i in range(100_000)}
    options = dict(marker=marker, kind="committed", owner_root=tmp_path)
    # The inventory at the exact count bound still has to fit in the catalog.
    with pytest.raises(MaintenanceProtocolError, match="requires .* bytes.*8388608-byte limit"):
        maintenance_recovery.check_managed_recovery_catalog(entries, **options)
    entries["extra"] = entry
    with pytest.raises(MaintenanceProtocolError, match="100001 files.*100000-file limit"):
        maintenance_recovery.check_managed_recovery_catalog(entries, **options)


def test_spill_data_and_index_capacity_are_measured_separately():
    from llm_wiki_engine.storage_spool import ByteSpool

    with ByteSpool(max_bytes=3, max_index_bytes=129) as spool:
        spool["x"] = b"abc"
        with pytest.raises(storage.KnowledgeStorageError, match="spill quota.*bytes.*4.*3"):
            spool["x"] = b"d"
        with pytest.raises(storage.KnowledgeStorageError, match="index bytes.*258.*129"):
            spool["y"] = b""

"""Capacity decisions use the whole writer proposal, including recovery data."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
import errno
import json
import os
import stat
import shutil
import re
import subprocess
from types import SimpleNamespace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.cli import main
from llm_wiki_cli.services import sync_analysis_cache
from llm_wiki_cli.services.source_snapshot import build_source_snapshot
from llm_wiki_cli.services.sync_runtime import SyncAborted
from llm_wiki_engine import knowledge_packs, knowledge_storage as storage, knowledge_storage_diagnostics as diagnostics
from llm_wiki_engine import maintenance_recovery, sync_recovery as recovery
from llm_wiki_engine.io import write_bytes_atomic
from llm_wiki_engine.knowledge_storage_lifecycle import _committed_inputs
from llm_wiki_engine.maintenance_protocol import snapshot_wiki
from tests.knowledge_fixtures import one_module_two_entities_fixture
from tests.test_sync_page_transitions import _sync, _wiki_bytes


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
@pytest.mark.parametrize("ignored", [False, True])
def test_sync_warns_before_it_reaches_a_limit(tmp_path, monkeypatch, capsys, layout, ignored):
    source, wiki = _project(tmp_path, monkeypatch, layout)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    if ignored:
        (tmp_path / ".gitignore").write_text("wiki/\n")
    monkeypatch.setattr("sys.argv", ["llm-wiki", "sync", "--src-dir", "source", "--wiki-dir", "wiki"])

    def sync(text):
        (source / "new.py").write_text(f'class New:\n    """{text}"""\n')
        main()
        assert text in (wiki / "entities/New.md").read_text()
        output = capsys.readouterr()
        assert "% of a limit" not in output.out
        return [line for line in output.err.splitlines() if "% of a limit" in line]

    assert sync("First.") == []
    rows = {row["quantity"]: row for row in diagnostics.storage_report(wiki, full=True)["capacity"]}
    # The names of some files are hashes, so their number can change by a few with every content.
    limit = rows["files"]["used"]
    monkeypatch.setattr(diagnostics, "MAX_READ_OBJECTS", limit)
    # Without a delivery, there is no limit for the number of files.
    warnings = sync("Second.")
    assert len(warnings) == (not ignored)
    assert all(re.match(rf"Warning: The wiki uses \d+ % of a limit: files \d+, limit {limit}\. ", line) for line in warnings)
    monkeypatch.setattr(diagnostics, "MAX_EXPANDED_BYTES", max(row["used"] for name, row in rows.items() if name != "files") // 2)
    warning, = sync("Third.")
    assert "sync stops at the limit" in warning and "files" not in warning.partition(" limit ")[0]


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


def test_blocked_proposed_only_recovery_shard_refuses_before_mutation_and_retries(tmp_path, monkeypatch, capsys):
    from llm_wiki_engine.maintenance_protocol import _recovery_parent

    source, wiki = _project(tmp_path, monkeypatch, "packed-v4-deflate")
    api.adopt_maintenance(str(source), str(wiki), recovery_dir=tmp_path / "adoption")
    original = snapshot_wiki(wiki)
    proposed = {}
    check = recovery.check_sync_capacity

    def observe(live, staged, plan, ledger):
        result = check(live, staged, plan, ledger)
        proposed.update(snapshot_wiki(staged))
        return result

    with monkeypatch.context() as patch:
        patch.setattr(recovery, "check_sync_capacity", observe)
        _sync(wiki, src_dir=str(source), dry_run=True)
    store = _recovery_parent(wiki) / "maintenance-preimages"
    existing = {storage.digest(raw)[7:9] for raw in original.values()}
    shard = next(store / ".objects" / storage.digest(raw)[7:9]
                 for name, raw in sorted(proposed.items())
                 if name.endswith(".md") and storage.digest(raw)[7:9] not in existing)
    shard.parent.mkdir(parents=True, exist_ok=True)
    shard.write_bytes(b"keep this evidence")
    old_store = snapshot_wiki(store)
    for preview in (True, False):
        with pytest.raises(SyncAborted) as error:
            _sync(wiki, src_dir=str(source), dry_run=preview, force=not preview)
        assert error.value.code == 2
        diagnostic = capsys.readouterr().err
        assert str(shard) in diagnostic and "directory" in diagnostic and "retry" in diagnostic
        assert snapshot_wiki(wiki) == original and snapshot_wiki(store) == old_store
    shard.rename(tmp_path / "preserved-evidence")
    _sync(wiki, src_dir=str(source), force=True)
    assert (wiki / "entities/New.md").is_file()
    _committed_inputs(wiki)


@pytest.mark.parametrize("where", [
    "store", "object-parent", "committed-parent", "committed-catalog", "committed-completion",
    "preimage-completion", "publication-journal", "linked-journal", "oversize-completion", "lock",
    "unknown-completion", "unknown-journal", "redirected-shard",
])
def test_preflight_validates_each_recovery_destination_read_only(tmp_path, monkeypatch, where):
    from llm_wiki_engine.maintenance_protocol import (
        MaintenanceProtocolError, WikiWriteBasis, _recovery_directory, captured_wiki_files,
    )
    from llm_wiki_engine.maintenance_state import new_identity

    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "kept.md").write_bytes(b"before")
    marker = {
        "schema_version": "llm-wiki-maintenance-adoption/v1",
        "adoption_id": new_identity(), "min_manifest_version": 7,
        "features": {"implementation_evidence": 1, "maintenance_state": 1, "ordinary_acknowledgment": 1},
    }
    with captured_wiki_files(wiki) as files:
        basis = WikiWriteBasis(wiki, files.fork())
        basis.expected["extra.md"] = b"after"
        preimage = _recovery_directory(wiki, files, marker)
        committed = _recovery_directory(wiki, basis.expected, marker) / "committed"
        store = preimage.parent
        target = {
            "store": store,
            "object-parent": store / ".objects",
            "committed-parent": committed.parent,
            "committed-catalog": committed / maintenance_recovery.CATALOG_FILENAME,
            "committed-completion": committed / maintenance_recovery.COMPLETION_FILENAME,
            "preimage-completion": preimage / maintenance_recovery.COMPLETION_FILENAME,
            "publication-journal": preimage / "publication-journal.json",
            "linked-journal": preimage / "publication-journal.json",
            "unknown-journal": preimage / "publication-journal.json",
            "unknown-completion": committed / maintenance_recovery.COMPLETION_FILENAME,
            "redirected-shard": store / ".objects" / storage.digest(b"after")[7:9],
            "oversize-completion": committed / maintenance_recovery.COMPLETION_FILENAME,
            "lock": store / "maintenance-recovery.lock",
        }[where]
        target.parent.mkdir(parents=True, exist_ok=True)
        if where in {"store", "object-parent", "committed-parent"}:
            target.write_bytes(b"cannot be a directory")
        elif where == "oversize-completion":
            target.write_bytes(b"x" * (8 * 1024 * 1024 + 1))
        elif where == "linked-journal":
            redirect = tmp_path / "unrelated"
            redirect.write_bytes(b"must remain untouched")
            target.hardlink_to(redirect)
        elif where.startswith("unknown-"):
            target.write_bytes(b'{"unrelated":true}\n')
        elif where == "redirected-shard":
            redirect = tmp_path / "external"
            redirect.mkdir()
            try:
                target.symlink_to(redirect, target_is_directory=True)
            except OSError as exc:
                if (exc.errno not in {errno.EACCES, errno.EPERM, errno.ENOSYS, errno.ENOTSUP}
                        and getattr(exc, "winerror", None) != 1314):
                    raise
                # A non-privileged Windows account may not create symlinks.
                # Exercise the separate reparse-point guard on a real directory.
                target.mkdir()
                _file_flag(monkeypatch, target, attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
        else:
            target.mkdir()
        old = {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
        with pytest.raises(MaintenanceProtocolError, match="recovery.*retry") as stopped:
            maintenance_recovery.planned_recovery_bytes(wiki, marker, basis, {})
        assert str(target) in str(stopped.value)
        if where == "redirected-shard":
            assert "reparse" in str(stopped.value) and not any(redirect.iterdir())
        if where == "oversize-completion":
            assert "8388609" in str(stopped.value) and "8388608" in str(stopped.value)
        assert old == {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}


def test_new_page_journal_rejects_non_directory_ancestor_without_creating_scratch(tmp_path, monkeypatch, capsys):
    source, wiki = _project(tmp_path, monkeypatch, "v1")
    original = snapshot_wiki(wiki)
    blocked = tmp_path / "journal-parent"
    blocked.write_bytes(b"retain this file")
    monkeypatch.setattr(recovery, "_journal_base", lambda _: blocked / "sync-new-pages")
    for preview in (True, False):
        with pytest.raises(SyncAborted) as stopped:
            _sync(wiki, src_dir=str(source), dry_run=preview, force=not preview)
        assert stopped.value.code == 2
        diagnostic = capsys.readouterr().err
        assert str(blocked) in diagnostic and "retry" in diagnostic
        assert snapshot_wiki(wiki) == original and blocked.read_bytes() == b"retain this file"


def test_preview_rejects_occupied_new_page_scratch_before_touching_live_wiki(tmp_path, monkeypatch, capsys):
    from uuid import uuid4

    source, wiki = _project(tmp_path, monkeypatch, "v1")
    original = snapshot_wiki(wiki)
    transaction = uuid4()
    base = tmp_path / "sync-new-pages"
    occupied = base / str(transaction)
    occupied.mkdir(parents=True)
    (occupied / "sync-recovery.json").write_bytes(b"previous recovery")
    prior = snapshot_wiki(base)
    monkeypatch.setattr(recovery, "_journal_base", lambda _: base)
    monkeypatch.setattr(recovery, "uuid4", lambda: transaction)
    for preview in (True, False):
        with pytest.raises(SyncAborted):
            _sync(wiki, src_dir=str(source), dry_run=preview, force=not preview)
        diagnostic = capsys.readouterr().err
        assert str(occupied) in diagnostic and "occupied" in diagnostic and "retry" in diagnostic
        assert snapshot_wiki(wiki) == original and snapshot_wiki(base) == prior


def test_staged_copy_cannot_hide_a_linked_live_write_target(tmp_path, monkeypatch, capsys):
    source, wiki = _project(tmp_path, monkeypatch, "v1")
    target = wiki / "entities/Existing.md"
    alias = tmp_path / "other-owner.md"
    alias.hardlink_to(target)
    original = _wiki_bytes(wiki)
    for preview in (True, False):
        with pytest.raises(SyncAborted):
            _sync(wiki, src_dir=str(source), dry_run=preview, force=not preview)
        diagnostic = capsys.readouterr().err
        assert str(target) in diagnostic and "retry" in diagnostic
        assert _wiki_bytes(wiki) == original and target.samefile(alias)


def _file_flag(monkeypatch, protected, flag=None, *, attributes=0):
    """Expose native stat flags at one real destination, including on non-BSD hosts."""
    original = maintenance_recovery.fresh_no_follow_stat

    def flagged(path):
        result = original(path)
        if path != protected:
            return result
        return SimpleNamespace(
            st_mode=result.st_mode, st_nlink=result.st_nlink, st_uid=result.st_uid,
            st_flags=getattr(stat, flag) if flag else getattr(result, "st_flags", 0),
            st_file_attributes=getattr(result, "st_file_attributes", 0) | attributes,
        )

    monkeypatch.setattr(maintenance_recovery, "fresh_no_follow_stat", flagged)


@pytest.mark.parametrize("flag", [
    "UF_IMMUTABLE", "SF_IMMUTABLE", "UF_APPEND", "SF_APPEND", "UF_NOUNLINK", "SF_NOUNLINK",
])
def test_native_flags_block_replacement_but_allow_reusing_exact_existing_bytes(tmp_path, monkeypatch, flag):
    from llm_wiki_engine.maintenance_protocol import MaintenanceProtocolError

    target = tmp_path / "receipt"
    target.write_bytes(b"reusable")
    _file_flag(monkeypatch, target, flag)
    targets = maintenance_recovery._Destinations()
    assert targets.read(target, 8) == b"reusable"
    with pytest.raises(MaintenanceProtocolError, match="receipt.*flag.*retry") as stopped:
        targets.check(target, replace=True)
    assert stopped.value.reason == "recovery-invalid"


@pytest.mark.parametrize("flag", ["UF_IMMUTABLE", "SF_IMMUTABLE", "UF_APPEND", "SF_APPEND"])
def test_locked_destination_directory_rejects_replacement_and_creation(tmp_path, monkeypatch, flag):
    from llm_wiki_engine.maintenance_protocol import MaintenanceProtocolError

    parent = tmp_path / "destination"
    parent.mkdir()
    existing = parent / "existing"
    existing.write_bytes(b"reusable")
    _file_flag(monkeypatch, parent, flag)
    targets = maintenance_recovery._Destinations()
    assert targets.read(existing, 8) == b"reusable"
    for path in (existing, parent / "new", parent / "new-shard" / "new"):
        with pytest.raises(MaintenanceProtocolError, match="destination.*flag.*retry"):
            targets.check(path, replace=True)
    assert list(parent.iterdir()) == [existing]


def test_read_only_receipt_replacement_obeys_native_file_policy(tmp_path):
    from llm_wiki_engine.maintenance_protocol import MaintenanceProtocolError

    receipt = tmp_path / "receipt"
    receipt.write_bytes(b"previous")
    targets = maintenance_recovery._Destinations()
    receipt.chmod(0o444)
    if os.name == "nt":
        try:
            assert targets.read(receipt, 8) == b"previous"
            with pytest.raises(MaintenanceProtocolError, match="read-only"):
                targets.read(receipt, 8, replace=True)
        finally:
            receipt.chmod(0o600)
    # On POSIX, the directory permits replacement even while mode is 0444.
    assert targets.read(receipt, 8, replace=True) == b"previous"
    recovery.atomic_write_guarded_bytes(receipt, b"new", expected_existing=b"previous")
    assert receipt.read_bytes() == b"new"


@contextmanager
def _locked_target(monkeypatch, path):
    """Use native locks when supported, otherwise inject only the file's metadata."""
    if os.name == "nt":
        mode = stat.S_IMODE(path.stat().st_mode)
        try:
            path.chmod(stat.S_IREAD)
            assert getattr(path.stat(), "st_file_attributes") & stat.FILE_ATTRIBUTE_READONLY
            yield "read-only"
        finally:
            path.chmod(mode)
    elif hasattr(os, "chflags"):
        chflags = getattr(os, "chflags")
        flags = getattr(path.stat(), "st_flags")
        try:
            chflags(path, flags | stat.UF_IMMUTABLE)
            assert getattr(path.stat(), "st_flags") & stat.UF_IMMUTABLE
            yield "flag"
        finally:
            chflags(path, flags)
    else:
        with monkeypatch.context() as patch:
            _file_flag(patch, path, "UF_IMMUTABLE")
            yield "flag"


def test_locked_committed_receipt_blocks_preview_and_force_then_permits_retry(tmp_path, monkeypatch, capsys):
    from llm_wiki_engine.maintenance_protocol import _recovery_parent

    monkeypatch.chdir(tmp_path)
    source, wiki = tmp_path / "src", tmp_path / "wiki"
    source.mkdir()
    module = source / "catalog.py"
    module.write_text("def items(code):\n    return [code]\n")
    api.bootstrap_wiki(source, wiki, knowledge_format="v1", skip_flows=True, skip_workflows=True)
    api.adopt_maintenance(str(source), str(wiki), recovery_dir=tmp_path / "adoption")
    original = snapshot_wiki(wiki)
    module.write_text("def items(code):\n    return [code, code]\n")
    _sync(wiki, src_dir=str(source), force=True)
    proposed = snapshot_wiki(wiki)
    store = _recovery_parent(wiki) / "maintenance-preimages"
    receipt, = store.glob("*/committed/" + maintenance_recovery.COMPLETION_FILENAME)
    catalog = receipt.parent / maintenance_recovery.CATALOG_FILENAME
    assert maintenance_recovery.load_recovery_catalog(receipt.parent, json.loads(catalog.read_bytes())) == proposed

    # Revisit a genuine generation without changing the existing recovery store.
    assert original.keys() == proposed.keys()
    for name, raw in original.items():
        if raw != proposed[name]:
            (wiki / name).write_bytes(raw)
    _committed_inputs(wiki)
    baseline = snapshot_wiki(store)
    with _locked_target(monkeypatch, receipt) as reason:
        for preview in (True, False):
            with pytest.raises(SyncAborted) as error:
                _sync(wiki, src_dir=str(source), dry_run=preview, force=not preview)
            assert error.value.code == 2
            diagnostic = capsys.readouterr().err
            assert str(receipt) in diagnostic and reason in diagnostic and "retry" in diagnostic
            assert snapshot_wiki(wiki) == original and snapshot_wiki(store) == baseline
    # The catalog itself is immutable content and can safely stay locked.
    with _locked_target(monkeypatch, catalog):
        _sync(wiki, src_dir=str(source), force=True)
        assert snapshot_wiki(wiki) == proposed


def test_locked_older_catalog_remains_intact_during_retention(tmp_path, monkeypatch):
    from llm_wiki_engine.maintenance_state import new_identity
    from tests.test_maintenance_recovery_catalogs import _generation

    marker = {
        "schema_version": "llm-wiki-maintenance-adoption/v1",
        "adoption_id": new_identity(), "min_manifest_version": 7,
        "features": {"implementation_evidence": 1, "maintenance_state": 1, "ordinary_acknowledgment": 1},
    }
    store = tmp_path / "maintenance-preimages"
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    _, old, _ = _generation(store, wiki, marker, 1)
    _, current, _ = _generation(store, wiki, marker, 2)
    protected = snapshot_wiki(old)
    _file_flag(monkeypatch, old / maintenance_recovery.CATALOG_FILENAME, "UF_IMMUTABLE")
    report = maintenance_recovery.retain_recovery_catalogs(
        store, owner_root=wiki, marker=marker, newest_committed=current, keep_successful=1,
    )
    assert report["skipped_catalogs"] == 1
    assert snapshot_wiki(old) == protected


def test_recovery_lock_requires_an_openable_file_even_when_replacement_is_unnecessary(tmp_path, monkeypatch):
    from llm_wiki_engine.maintenance_protocol import MaintenanceProtocolError

    lock = tmp_path / "maintenance-recovery.lock"
    lock.touch()
    _file_flag(monkeypatch, lock, "UF_APPEND")
    with pytest.raises(MaintenanceProtocolError, match="flag.*retry"):
        maintenance_recovery._Destinations().check(lock, lock=True)


def test_destination_access_distinguishes_creation_from_modifying_existing_files(tmp_path, monkeypatch):
    from llm_wiki_engine.maintenance_protocol import MaintenanceProtocolError

    directory = tmp_path / "recovery"
    directory.mkdir()
    target = directory / "maintenance-recovery.lock"
    target.touch()
    targets = maintenance_recovery._Destinations()
    if os.name == "nt":
        try:
            target.chmod(stat.S_IREAD)
            assert not targets.check(directory / "new")
            assert targets.check(target)
            with pytest.raises(MaintenanceProtocolError, match="read and write access.*retry"):
                targets.check(target, lock=True)
        finally:
            target.chmod(stat.S_IWRITE)
        assert targets.check(target, lock=True)
    else:
        directory.chmod(0o1777)
        monkeypatch.setattr(os, "geteuid", lambda: target.stat().st_uid + 1)
        assert not targets.check(directory / "new")
        with pytest.raises(MaintenanceProtocolError, match="sticky bit.*retry"):
            targets.check(target, replace=True)

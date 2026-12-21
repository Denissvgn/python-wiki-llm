"""Immutable adoption detection and guarded maintenance publication basis."""

from __future__ import annotations

from .layout import DEFAULT_LAYOUT

import asyncio
from collections.abc import Iterator, Mapping, MutableMapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import threading
from typing import Any

from llm_wiki_engine.filesystem_guard import ensure_guarded_directory, atomic_write_guarded_bytes
from llm_wiki_engine.integrations import attributes
from llm_wiki_engine.io import first_unsafe_path_component
from .knowledge_storage import canonical_bytes, digest, MAX_EXPANDED_BYTES
from .knowledge_storage_io import read_guarded, _absolute_path
from llm_wiki_engine.progress import observed_phase
from .storage_spool import ByteSpool

# Host-owned types the knowledge core only passes through (see integrations).
SourceSnapshot = Any
CommittedKnowledgeState = Any

ADOPTION_FILENAME = DEFAULT_LAYOUT.maintenance_adoption
STORAGE_LOCK_FILENAME = DEFAULT_LAYOUT.storage_lock
_OWNED_STORAGE: ContextVar[tuple | None] = ContextVar("llm_wiki_storage_owner", default=None)
_OWNED_GOVERNANCE: ContextVar[tuple | None] = ContextVar("llm_wiki_governance_owner", default=None)
_STORAGE_STAGING_ISSUER = object()
_PUBLICATION_ROOTS = (
    DEFAULT_LAYOUT.surface_index, DEFAULT_LAYOUT.knowledge_index, DEFAULT_LAYOUT.manifest, ADOPTION_FILENAME,
)


class MaintenanceProtocolError(ValueError):
    def __init__(self, reason: str, message: str):
        self.reason = reason
        super().__init__(message)


def _identity():
    try:
        task = asyncio.current_task()
    except RuntimeError:
        task = None
    return os.getpid(), threading.get_ident(), id(task) if task is not None else None


@contextmanager
def storage_writer_lock(wiki_dir: str | Path) -> Iterator[None]:
    """Reuse only the same verified operation's non-reentrant storage lock."""
    from .knowledge_governance import governance_lock

    root = _absolute_path(Path(wiki_dir))
    key = (str(root), *_identity())
    if _OWNED_STORAGE.get() == key:
        yield
        return
    with governance_lock(root, _lock_filename=STORAGE_LOCK_FILENAME):
        token = _OWNED_STORAGE.set(key)
        try:
            yield
        finally:
            _OWNED_STORAGE.reset(token)


@contextmanager
def governance_writer_lock(wiki_dir: str | Path) -> Iterator[None]:
    from .knowledge_governance import governance_lock

    root = _absolute_path(Path(wiki_dir))
    key = (str(root), *_identity())
    if _OWNED_GOVERNANCE.get() == key:
        yield
        return
    if _OWNED_STORAGE.get() == key:
        raise MaintenanceProtocolError("lock-order", "Governance lock must precede storage publication")
    with governance_lock(root):
        token = _OWNED_GOVERNANCE.set(key)
        try:
            yield
        finally:
            _OWNED_GOVERNANCE.reset(token)


def load_adoption_marker(wiki_dir: str | Path) -> dict | None:
    from .maintenance_state import validate_maintenance_adoption
    from llm_wiki_engine.request_json import _pairs, _constant

    path = _absolute_path(Path(wiki_dir)) / ADOPTION_FILENAME
    if not path.exists() and not path.is_symlink():
        return None
    try:
        raw = read_guarded(path, 65536).content
        value = json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant)
        marker = validate_maintenance_adoption(value)
        if raw != canonical_bytes(marker):
            raise ValueError("adoption marker must retain canonical immutable bytes")
        return marker
    except (ValueError, OSError, TypeError) as exc:
        raise MaintenanceProtocolError("adoption-invalid", f"Maintenance adoption marker is invalid: {exc}") from exc


def guard_maintenance_owner(wiki_dir: str | Path, manifest=None):
    """Never seed or repair an adopted wiki whose durable authority was lost."""
    from .sync_manifest import SyncManifest
    from .maintenance_state import maintenance_state_hash, validate_maintenance_state

    root = _absolute_path(Path(wiki_dir))
    (guard_incomplete_bootstrap,) = attributes("bootstrap_recovery", "guard_incomplete_bootstrap")

    guard_incomplete_bootstrap(root)
    marker = load_adoption_marker(root)
    try:
        if manifest is None:
            manifest = SyncManifest.load(root)
    except FileNotFoundError:
        if marker is None:
            return None
        raise MaintenanceProtocolError("owner-missing", "Maintenance owner is missing; restore a complete committed recovery snapshot") from None
    except (ValueError, OSError, TypeError) as exc:
        if marker is None:
            raise
        raise MaintenanceProtocolError("owner-invalid", "Adopted maintenance owner is invalid; complete recovery is required") from exc
    state = getattr(manifest, "maintenance_state", None)
    if marker is None:
        if state is not None:
            raise MaintenanceProtocolError("adoption-missing", "Maintenance owner exists without its immutable adoption marker")
        return None
    if state is None:
        raise MaintenanceProtocolError("owner-incompatible", "Adoption marker exists with a legacy owner; complete recovery is required")
    state = validate_maintenance_state(state)
    marker_hash = digest(canonical_bytes(marker))
    if state["adoption_id"] != marker["adoption_id"] or state["guard_hash"] != marker_hash:
        raise MaintenanceProtocolError("adoption-mismatch", "Maintenance authority does not bind the immutable marker")
    commitments = manifest.artifact_hashes
    if commitments is None or commitments.maintenance_adoption_hash != marker_hash:
        raise MaintenanceProtocolError("adoption-mismatch", "Manifest does not commit the immutable maintenance marker")
    payload = manifest.to_payload()
    if payload.get("version") != 7 or payload.get("adoption_id") != marker["adoption_id"] or payload.get("maintenance_state_hash") != maintenance_state_hash(state):
        raise MaintenanceProtocolError("owner-mismatch", "Maintenance owner identity or state commitment disagrees")
    return marker


def _wiki_files(wiki_dir: str | Path, *, include_transient=False):
    root = _absolute_path(Path(wiki_dir))
    if not root.exists():
        return
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if relative in {DEFAULT_LAYOUT.storage_lock, DEFAULT_LAYOUT.governance_lock} or path.name == "llm-wiki-sync-analysis.lock":
            continue
        if not include_transient and relative.startswith((".llm-wiki-locks/", DEFAULT_LAYOUT.page_move_recovery_prefix)):
            continue
        if first_unsafe_path_component(path) is not None:
            raise MaintenanceProtocolError("unsafe-wiki", "Maintenance preimage cannot follow symbolic links")
        if path.is_dir():
            continue
        yield path, relative


def snapshot_wiki(wiki_dir: str | Path, *, include_transient: bool = False) -> dict[str, bytes]:
    return {relative: read_guarded(path, MAX_EXPANDED_BYTES).content
            for path, relative in _wiki_files(wiki_dir, include_transient=include_transient)}


@observed_phase("maintenance_snapshot")
def _capture_spooled_wiki(root: Path, spool: ByteSpool) -> None:
    from .maintenance_recovery import _MAX_FILES

    for path, relative in _wiki_files(root):
        if len(spool) >= _MAX_FILES:
            raise MaintenanceProtocolError(
                "wiki-limit", f"Maintenance recovery file limit exceeded: at least {len(spool) + 1} "
                f"files, limit {_MAX_FILES}. Review eligible storage cleanup separately before retrying."
            )
        spool[relative] = read_guarded(path, MAX_EXPANDED_BYTES).content


@contextmanager
def captured_wiki_files(root: Path):
    with ByteSpool(max_bytes=8_589_934_592, max_index_bytes=67_108_864,
                   max_entry_bytes=MAX_EXPANDED_BYTES) as files:
        _capture_spooled_wiki(root, files)
        yield files


def check_planned_recovery(root, plan, basis, additional_writes):
    """Size the live preimage and proposed final catalog before any live write."""
    from .maintenance_recovery import check_managed_recovery_catalog

    if plan.maintenance_adoption is None:
        return
    if basis is None:
        # A standalone historical release preview has no active writer.
        with captured_wiki_files(root) as files:
            check_planned_recovery(root, plan, WikiWriteBasis(root, files), additional_writes)
        return
    changes = {name: raw for name, raw in additional_writes.items() if raw != basis.expected.get(name)}
    if not (basis.changed or plan.changed or changes):
        return
    marker = json.loads(plan.maintenance_adoption.content)
    check_managed_recovery_catalog(basis.preimages.file_commitments(), marker=marker,
                                   kind="captured-preimage", owner_root=root)
    projected = basis.expected.file_commitments()
    for name, raw in changes.items():
        projected[name] = {"hash": digest(raw), "bytes": len(raw)}
    for write in (plan.surface_index, plan.knowledge_index, plan.manifest, *plan.storage_objects):
        if write.needs_write:
            projected[write.relative_path] = {"hash": write.content_hash, "bytes": len(write.content)}
    check_managed_recovery_catalog(projected, marker=marker, kind="committed", owner_root=root)


@dataclass(frozen=True)
class _StorageStagingAuthority:
    basis: object
    state: CommittedKnowledgeState
    source_snapshot: SourceSnapshot
    _issued: object | None = field(default=None, init=False, repr=False)
    _active: bool = field(default=True, init=False, repr=False)


def _hash_addressed_storage(relative: str, content: bytes) -> bool:
    from .knowledge_storage import object_path
    from .manifest_storage import object_path as manifest_object_path
    from .knowledge_packs import PACK_NAME, index_path, index_page_path

    commitment = digest(content)
    if relative in {object_path(commitment), manifest_object_path(commitment),
                    index_path(commitment), index_page_path(commitment)}:
        return True
    packed = PACK_NAME.fullmatch(relative)
    return packed is not None and packed.group(2) == commitment[7:]


@dataclass
class WikiWriteBasis:
    root: Path
    expected: MutableMapping[str, bytes]
    source_snapshot: SourceSnapshot | None = None
    recovery_directory: Path | None = None
    eligible_images: dict[str, list[str | None]] | None = None
    include_transient: bool = False
    recovery_marker: dict | None = None
    recovery_started: bool = True
    changed: bool = False
    preimages: Mapping[str, bytes] = field(init=False)
    _storage_staging: _StorageStagingAuthority | None = field(default=None, init=False, repr=False)

    def __post_init__(self):
        self.preimages = self.expected.fork() if isinstance(self.expected, ByteSpool) else dict(self.expected)

    def _relative(self, path: Path) -> str | None:
        absolute = _absolute_path(path)
        return absolute.relative_to(self.root).as_posix() if absolute.is_relative_to(self.root) else None

    def bind_committed_state(self, state: CommittedKnowledgeState) -> None:
        """Bind one owning sync's validated prior closure, never a caller skip flag."""
        from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS
        (CommittedKnowledgeState,) = attributes("committed_knowledge", "CommittedKnowledgeState")

        if (ACTIVE_WRITE_BASIS.get() is not self or self.changed
                or self.source_snapshot is None or self.recovery_marker is None):
            raise MaintenanceProtocolError("staging-owner", "Storage staging requires its unchanged active adopted writer")
        if not isinstance(state, CommittedKnowledgeState):
            raise TypeError("storage staging requires an issued committed knowledge state")
        state.require_for(self.root)
        if state.artifacts is None:
            raise TypeError("storage staging requires a complete validated committed closure")
        for name in _PUBLICATION_ROOTS:
            captured = state.captured_bytes.get(name)
            if captured is None or self.preimages.get(name) != captured or self.expected.get(name) != captured:
                raise MaintenanceProtocolError("staging-owner", "Committed roots differ from the adopted writer's exact preimage")
        self._close_storage_staging()
        authority = _StorageStagingAuthority(self, state, self.source_snapshot)
        object.__setattr__(authority, "_issued", _STORAGE_STAGING_ISSUER)
        self._storage_staging = authority

    def _close_storage_staging(self) -> None:
        if self._storage_staging is not None:
            object.__setattr__(self._storage_staging, "_active", False)
        self._storage_staging = None

    def _is_unreferenced_storage_staging(self, relative, content, previous, current) -> bool:
        from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS

        authority = self._storage_staging
        if (not isinstance(authority, _StorageStagingAuthority) or not authority._active
                or authority._issued is not _STORAGE_STAGING_ISSUER or authority.basis is not self
                or ACTIVE_WRITE_BASIS.get() is not self or self.source_snapshot is not authority.source_snapshot
                or content is None or previous is not None or current is not None or relative in self.preimages):
            return False
        authority.state.require_for(self.root)
        artifacts = authority.state.artifacts
        if artifacts is None or relative in artifacts.storage_objects:
            return False
        if any(self.expected.get(name) != authority.state.captured_bytes.get(name) for name in _PUBLICATION_ROOTS):
            return False
        return _hash_addressed_storage(relative, content)

    def before_write(self, path: Path, content: bytes | None) -> None:
        relative = self._relative(path)
        if relative is None:
            return
        if relative == DEFAULT_LAYOUT.manifest:
            self.assert_current()
        previous = self.expected.get(relative)
        if relative == ADOPTION_FILENAME and previous is not None and previous != content:
            raise MaintenanceProtocolError("adoption-immutable", "Maintenance adoption marker cannot be replaced or removed")
        if path.exists() or path.is_symlink():
            current = read_guarded(_absolute_path(path), MAX_EXPANDED_BYTES).content
        else:
            current = None
        if current != previous:
            raise MaintenanceProtocolError("wiki-changed", f"Captured wiki input changed before publication: {relative}")
        if current == content:
            return
        staging = self._is_unreferenced_storage_staging(relative, content, previous, current)
        if relative in _PUBLICATION_ROOTS:
            self._close_storage_staging()
        if relative != DEFAULT_LAYOUT.manifest:
            if not staging:
                self.assert_source_current()
        if self.recovery_directory is not None:
            if not self.recovery_started:
                save_recovery_snapshot(self.recovery_directory, self.preimages,
                                       marker=self.recovery_marker, kind="captured-preimage",
                                       owner_root=self.root)
                self.recovery_started = True
            if self.eligible_images is None:
                self.eligible_images = {name: [digest(raw)] for name, raw in self.expected.items()}
            images = self.eligible_images.setdefault(relative, [None])
            planned_hash = digest(content) if content is not None else None
            if planned_hash not in images:
                images.append(planned_hash)
            # Record the eligible postimage before the atomic replacement.
            from .maintenance_recovery import publication_journal

            journal_path = self.recovery_directory / "publication-journal.json"
            old_journal = read_guarded(journal_path, MAX_EXPANDED_BYTES).content if journal_path.exists() else None
            preimage = read_guarded(self.recovery_directory / "maintenance-recovery.json", MAX_EXPANDED_BYTES)
            journal = publication_journal(digest(preimage.content), self.eligible_images)
            atomic_write_guarded_bytes(journal_path, journal, expected_existing=old_journal)


    def after_write(self, path: Path, content: bytes | None) -> None:
        relative = self._relative(path)
        if relative is None:
            return
        previous = self.expected.get(relative)
        if previous != content:
            self.changed = True
        if content is None:
            self.expected.pop(relative, None)
            return
        if relative == ADOPTION_FILENAME and previous is not None and previous != content:
            raise MaintenanceProtocolError("adoption-immutable", "Maintenance adoption marker cannot be replaced")
        if read_guarded(_absolute_path(path), max(1, len(content))).content != content:
            raise MaintenanceProtocolError("wiki-changed", "Published wiki bytes changed during the operation")
        if previous != content:
            self.expected[relative] = content

    @observed_phase("maintenance_verification")
    def assert_current(self) -> None:
        self.assert_source_current()
        seen = set()
        for path, relative in _wiki_files(self.root, include_transient=self.include_transient):
            seen.add(relative)
            if relative not in self.expected or read_guarded(path, MAX_EXPANDED_BYTES).content != self.expected[relative]:
                raise MaintenanceProtocolError("wiki-changed", "Wiki changed outside its captured publication operation")
        if seen != set(self.expected):
            raise MaintenanceProtocolError("wiki-changed", "Wiki changed outside its captured publication operation")

    def assert_source_current(self) -> None:
        if self.source_snapshot is not None:
            (source_snapshot_matches_current_files,) = attributes("source_snapshots", "source_snapshot_matches_current_files")

            if not source_snapshot_matches_current_files(self.source_snapshot):
                raise MaintenanceProtocolError("source-changed", "Source changed after maintenance capture")


@observed_phase("maintenance_recovery")
def save_recovery_snapshot(directory: Path, files: Mapping[str, bytes], *, marker: dict | None,
                           kind="committed", owner_root: Path | None = None):
    if owner_root is not None:
        from .maintenance_recovery import save_recovery_catalog
        return save_recovery_catalog(directory, files, marker=marker, kind=kind, owner_root=owner_root)
    root = _absolute_path(directory)
    ensure_guarded_directory(root, mode=0o700)
    metadata = {"schema_version": "llm-wiki-maintenance-recovery/v1", "marker": marker, "kind": kind,
                "files": {name: {"hash": digest(raw), "bytes": len(raw)}
                          for name in sorted(files) for raw in (files[name],)}}
    def entries():
        yield from files.items()
        yield "maintenance-recovery.json", canonical_bytes(metadata)
    for name, raw in entries():
        path = root / name
        ensure_guarded_directory(path.parent, mode=0o700)
        prior = read_guarded(path, MAX_EXPANDED_BYTES).content if path.exists() or path.is_symlink() else None
        if prior is not None and prior != raw:
            raise MaintenanceProtocolError("recovery-mismatch", "Recovery directory contains another preimage")
        if prior is None:
            atomic_write_guarded_bytes(path, raw, expected_existing=None)
    return metadata


def _recovery_parent(root: Path) -> Path:
    """Resolve regular Git metadata and linked-worktree common dirs guardedly."""
    for ancestor in (root, *root.parents):
        git = ancestor / ".git"
        if not git.exists() and not git.is_symlink():
            continue
        if first_unsafe_path_component(git) is not None:
            raise MaintenanceProtocolError("recovery-path", "Recovery Git metadata cannot follow symbolic links")
        if git.is_dir():
            return _absolute_path(git)
        raw = read_guarded(git, 8192).content.decode("utf-8").strip()
        if not raw.startswith("gitdir: ") or "\n" in raw or "\r" in raw:
            raise MaintenanceProtocolError("recovery-path", "Invalid linked-worktree Git metadata")
        metadata = _absolute_path(ancestor / raw[len("gitdir: "):])
        common_file = metadata / "commondir"
        if common_file.exists() or common_file.is_symlink():
            location = read_guarded(common_file, 8192).content.decode("utf-8").strip()
            if not location or "\n" in location or "\r" in location:
                raise MaintenanceProtocolError("recovery-path", "Invalid linked-worktree common directory")
            metadata = _absolute_path(metadata / location)
        if not metadata.is_dir():
            raise MaintenanceProtocolError("recovery-path", "Recovery Git directory is unavailable")
        return metadata
    return root.parent / ".llm-wiki-maintenance-recovery"


def _recovery_directory(root: Path, files: Mapping[str, bytes], marker=None) -> Path:
    from .maintenance_recovery import recovery_catalog_key

    parent = _recovery_parent(root)
    marker = marker if marker is not None else load_adoption_marker(root)
    hashes = files.content_hashes() if isinstance(files, ByteSpool) else {name: digest(files[name]) for name in sorted(files)}
    key = recovery_catalog_key(root, marker, hashes)
    return parent / "maintenance-preimages" / key


@contextmanager
def maintenance_write_operation(wiki_dir: str | Path, *, dry_run=False, recovery_dir: Path | None = None):
    """Hold locks from capture to publication; adopted writes retain preimages."""
    from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS

    root = _absolute_path(Path(wiki_dir))
    if dry_run:
        guard_maintenance_owner(root)
        yield None
        return
    with governance_writer_lock(root), storage_writer_lock(root):
        marker = guard_maintenance_owner(root)
        if marker is None:
            yield None
            return
        with captured_wiki_files(root) as files:
            directory = _absolute_path(Path(recovery_dir)) if recovery_dir is not None else _recovery_directory(root, files, marker)
            if directory == root or directory.is_relative_to(root):
                raise MaintenanceProtocolError("recovery-path", "Recovery preimages must be outside the managed wiki")
            basis = WikiWriteBasis(root, files.fork(), recovery_directory=directory,
                                   recovery_marker=marker, recovery_started=False)
            token = ACTIVE_WRITE_BASIS.set(basis)
            try:
                yield basis
                basis.assert_current()
                if basis.changed:
                    from .maintenance_recovery import mark_recovery_complete, retain_recovery_catalogs

                    committed_directory = _recovery_directory(root, basis.expected, marker) / "committed"
                    save_recovery_snapshot(committed_directory, basis.expected, marker=marker, owner_root=root)
                    mark_recovery_complete(directory, committed_directory)
                    retain_recovery_catalogs(committed_directory.parent.parent, owner_root=root,
                                             marker=marker, newest_committed=committed_directory)
            finally:
                basis._close_storage_staging()
                ACTIVE_WRITE_BASIS.reset(token)


def unlink_maintenance_page(path: Path) -> None:
    """Delete managed prose against the operation's captured exact preimage."""
    from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS
    from llm_wiki_engine.filesystem_guard import unlink_guarded_bytes

    basis = ACTIVE_WRITE_BASIS.get()
    if basis is None:
        path.unlink()
        return
    absolute = _absolute_path(path)
    relative = absolute.relative_to(basis.root).as_posix()
    expected = basis.expected.get(relative)
    if expected is None:
        raise MaintenanceProtocolError("wiki-changed", "Managed deletion lacks a captured preimage")
    unlink_guarded_bytes(absolute, expected=expected)

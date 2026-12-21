"""Explicit recovery of unchanged new Markdown pages from a rejected sync."""

from __future__ import annotations

from .layout import DEFAULT_LAYOUT

from contextlib import contextmanager
from dataclasses import dataclass, field
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tempfile
from typing import Any
from uuid import UUID, uuid4

from llm_wiki_engine.filesystem_guard import (
    atomic_write_guarded_bytes,
    ensure_guarded_directory,
    fresh_no_follow_stat,
    unlink_guarded_bytes,
)
from llm_wiki_engine.io import first_unsafe_path_component
from .knowledge_storage import canonical_bytes, digest
from .knowledge_storage_io import _absolute_path, _identity, read_guarded
from .maintenance_protocol import governance_writer_lock, storage_writer_lock
from llm_wiki_engine.request_json import _pairs, _constant
from llm_wiki_engine.wiki_write_basis import ACTIVE_SYNC_JOURNAL, ACTIVE_WRITE_BASIS
from llm_wiki_engine.host import emit

# The host's source snapshot type; the knowledge core only passes it through.
SourceSnapshot = Any

MAX_BYTES = 64 * 1024 * 1024
MAX_ANCHOR_BYTES = 64 * 1024 * 1024
MAX_FILE = 8 * 1024 * 1024
MAX_PAGES = 10_000
ANCHORS = (
    DEFAULT_LAYOUT.manifest,
    DEFAULT_LAYOUT.knowledge_index,
    DEFAULT_LAYOUT.surface_index,
    DEFAULT_LAYOUT.maintenance_adoption,
    DEFAULT_LAYOUT.governance,
)
SCHEMA = "llm-wiki-sync-new-page-recovery/v1"


class SyncRecoveryError(ValueError):
    """A recovery proof or operation cannot be admitted safely."""


def _bound(quantity: str, actual: int, limit: int) -> None:
    if actual > limit:
        raise SyncRecoveryError(
            f"Sync recovery {quantity} requires {actual}, above the bound of {limit}. "
            "Keep the accepted wiki and recovery files intact. Review the source scope "
            "or arrange a recovery-backed migration before retrying."
        )


def _journal_base(root: Path) -> Path:
    from .knowledge_governance import _governance_lock_root

    base = _governance_lock_root(root)
    if base == root:
        # Canonicalize the trusted OS temp directory (e.g. macOS /var).
        base = Path(tempfile.gettempdir()).resolve() / "llm-wiki-sync-recovery"
    return base / "sync-new-pages"


def _safe(path: Path) -> None:
    if first_unsafe_path_component(path) is not None:
        raise SyncRecoveryError(f"Sync recovery refuses unsafe path: {path}")


def _page(name: str) -> str:
    if not isinstance(name, str):
        raise SyncRecoveryError("Sync recovery page names must be strings")
    path = PurePosixPath(name)
    if (
        path.is_absolute()
        or str(path) != name
        or any(part in {".", ".."} or part.startswith(".") for part in path.parts)
        or "\\" in name
        or ":" in name
        or path.suffix != ".md"
    ):
        raise SyncRecoveryError(
            "Sync recovery requires a canonical relative Markdown path"
        )
    return name


def _authority(root: Path):
    result = {}
    for name in ANCHORS:
        path = root / name
        _safe(path)
        result[name] = read_guarded(path, MAX_ANCHOR_BYTES) if path.exists() else None
    return result


def _anchors(root: Path) -> dict[str, str | None]:
    return {
        name: digest(row.content) if row is not None else None
        for name, row in _authority(root).items()
    }


def _root_identity(root: Path) -> list[int]:
    _safe(root)
    info = root.stat()
    if not root.is_dir():
        raise SyncRecoveryError("Sync recovery wiki must be an existing directory")
    return [info.st_dev, info.st_ino]


def _policy_inputs(snapshot: SourceSnapshot) -> dict[str, str | None]:
    paths = {
        snapshot.root / ".gitignore",
        snapshot.root
        / (snapshot.source_selection_path or ".llm-wiki/source-selection.json"),
    }
    paths.update(snapshot.root / name for name in snapshot.captured_gitignore_paths)
    paths.update(
        snapshot.root / name
        for name, kinds in snapshot.captured_input_kinds.items()
        if "selection" in kinds
    )
    result = {}
    for path in sorted(paths):
        relative = path.relative_to(snapshot.root).as_posix()
        expected = snapshot.captured_content_hashes.get(relative)
        current = (
            digest(read_guarded(path, MAX_FILE).content) if path.exists() else None
        )
        if (
            relative == ".gitignore"
            and not snapshot.respect_ignores
            and relative not in snapshot.captured_content_hashes
        ):
            expected = current  # Not an input to this explicitly unfiltered capture.
        if current != expected:
            raise SyncRecoveryError("Source selection changed before sync writes")
        result[str(path)] = expected
    return result


def _owned_pages(manifest) -> set[str]:
    """Missing pages with committed outgoing owners are never new-page writes."""
    if manifest is None:
        return {"index.md", "log.md"}
    return {
        "index.md",
        "log.md",
        *manifest.page_source_mappings,
        *manifest.evidence_baselines,
        *manifest.tombstones,
    }


@dataclass
class NewPageJournal:
    root: Path
    snapshot: SourceSnapshot
    manifest: Any = None
    before: set[str] = field(init=False)
    record: dict[str, Any] = field(init=False)
    _source_paths: frozenset[str] = field(init=False, repr=False)
    directory: Path | None = None
    written_bytes: int = 0

    def __post_init__(self):
        self.before = {
            path.relative_to(self.root).as_posix() for path in self.root.rglob("*.md")
        } | _owned_pages(self.manifest)
        self.record = {
            "schema_version": SCHEMA,
            "transaction_id": str(uuid4()),
            "status": "writing",
            "wiki_root": str(self.root),
            "wiki_identity": _root_identity(self.root),
            "anchors": _anchors(self.root),
            "preexisting_pages": sorted(self.before),
            "source_paths": sorted(
                str(self.snapshot.root / name)
                for name in self.snapshot.selected_regular_paths
            ),
            "policy_inputs": _policy_inputs(self.snapshot),
            "pages": {},
        }
        self._source_paths = frozenset(self.record["source_paths"])

    def _persist(self):
        raw = canonical_bytes(self.record)
        _bound("journal bytes", len(raw), MAX_FILE)
        if self.directory is None:
            from .maintenance_recovery import _Destinations

            directory = _journal_base(self.root) / self.record["transaction_id"]
            _Destinations().check(directory, exclusive=True)
            self.directory = directory
        assert self.directory is not None
        ensure_guarded_directory(self.directory, mode=0o700)
        path = self.directory / "sync-recovery.json"
        previous = read_guarded(path, MAX_FILE).content if path.exists() else None
        atomic_write_guarded_bytes(path, raw, expected_existing=previous)

    def _record_page(self, name: str, content: bytes, identity=None):
        """Use identical admission rules for staged and live postimages."""
        for key in ("preexisting_pages", "source_paths", "policy_inputs"):
            _bound(f"baseline {key} entries", len(self.record[key]), MAX_PAGES)
        if str(self.root / _page(name)) in self._source_paths:
            raise SyncRecoveryError("Sync recovery cannot record a source-owned page")
        pages = self.record["pages"]
        _bound("postimage bytes", len(content), MAX_FILE)
        _bound("total postimage bytes", self.written_bytes + len(content), MAX_BYTES)
        _bound("distinct new pages", len(pages) + int(name not in pages), MAX_PAGES)
        _bound("postimages per page", len(pages.get(name, ())) + 1, MAX_PAGES)
        self.written_bytes += len(content)
        row = {"hash": digest(content), "bytes": len(content), "identity": identity}
        pages.setdefault(name, []).append(row)
        return row

    def before_write(self, path: Path, content: bytes | None):
        path = _absolute_path(path)
        if not path.is_relative_to(self.root) or path.suffix != ".md":
            return
        name = path.relative_to(self.root).as_posix()
        if name in self.before or content is None:
            return
        if path.exists() or path.is_symlink():
            current = read_guarded(path, MAX_FILE)
            if not any(
                row["identity"] == list(current.identity)
                and row["hash"] == digest(current.content)
                for row in self.record["pages"].get(name, ())
            ):
                raise SyncRecoveryError(
                    f"New sync page changed outside this operation: {name}"
                )
        row = self._record_page(name, content)
        self._persist()
        assert self.directory is not None
        backup = self.directory / (row["hash"][7:] + ".bin")
        if backup.exists():
            if read_guarded(backup, MAX_FILE).content != content:
                raise SyncRecoveryError("Sync recovery postimage collision")
        else:
            atomic_write_guarded_bytes(backup, content, expected_existing=None)

    def after_write(self, path: Path, content: bytes | None):
        path = _absolute_path(path)
        if not path.is_relative_to(self.root):
            return
        name = path.relative_to(self.root).as_posix()
        rows = self.record["pages"].get(name)
        if rows and content is not None:
            actual = read_guarded(path, MAX_FILE)
            if actual.content != content or rows[-1]["hash"] != digest(content):
                raise SyncRecoveryError("New sync page changed during publication")
            rows[-1]["identity"] = list(actual.identity)
            self._persist()

    def discard_committed(self):
        """Remove only this successful operation's verified private scratch."""
        assert self.directory is not None
        directory = self.directory
        identity = _root_identity(directory)
        expected = {"sync-recovery.json": canonical_bytes(self.record)}
        for rows in self.record["pages"].values():
            for row in rows:
                name = row["hash"][7:] + ".bin"
                raw = read_guarded(directory / name, MAX_FILE).content
                if len(raw) != row["bytes"] or digest(raw) != row["hash"]:
                    raise SyncRecoveryError("Committed sync scratch changed")
                expected[name] = raw
        if {path.name for path in directory.iterdir()} != set(expected):
            raise SyncRecoveryError("Committed sync scratch contains unrelated entries")
        for name, raw in expected.items():
            if read_guarded(directory / name, MAX_FILE).content != raw:
                raise SyncRecoveryError("Committed sync scratch changed")
        # Keep the committed marker until all postimages have been removed.
        for name in [
            *sorted(set(expected) - {"sync-recovery.json"}),
            "sync-recovery.json",
        ]:
            if _root_identity(directory) != identity:
                raise SyncRecoveryError("Committed sync scratch directory changed")
            unlink_guarded_bytes(directory / name, expected=expected[name])
        if _root_identity(directory) != identity:
            raise SyncRecoveryError("Committed sync scratch directory changed")
        directory.rmdir()  # Never recursively remove an unexpected entry.


def _check_space(*allocations: tuple[Path, int]) -> None:
    """Charge simultaneous writes together when their destinations share a disk."""
    devices: dict[int, tuple[Path, int]] = {}
    for path, size in allocations:
        if not size:
            continue
        path = _absolute_path(path)
        path = next((p for p in (path, *path.parents) if p.exists()), path)
        if not path.is_dir():
            raise SyncRecoveryError(f"Scratch destination is not a directory: {path}")
        device = path.stat().st_dev
        _, previous = devices.get(device, (path, 0))
        devices[device] = (path, previous + size)
    for path, needed in devices.values():
        free = shutil.disk_usage(path).free
        if needed > free:
            raise SyncRecoveryError(
                f"Sync scratch space on {path} requires {needed} bytes, only {free} bytes available. "
                "Free space outside the managed wiki and recovery store, then retry."
            )


def check_staging_space(live_wiki: Path, temp_root: Path) -> None:
    """Admit the initial private copy before generating any postimages."""
    live = _absolute_path(live_wiki)
    if _absolute_path(temp_root).is_relative_to(live):
        raise SyncRecoveryError("Choose a temporary directory outside the managed wiki before retrying.")
    size = 0
    for path in live.rglob("*"):
        if path.parent == live and path.name in {DEFAULT_LAYOUT.storage_lock, DEFAULT_LAYOUT.governance_lock}:
            continue
        info = path.lstat()  # copytree preserves links rather than following them
        if not stat.S_ISDIR(info.st_mode):
            size += info.st_size
    _check_space((temp_root, size))


@dataclass
class _StagedWrites:
    """Observe the writer's actual sequence without creating any recovery files."""

    staged: Path
    journal: NewPageJournal
    images: dict[str, set[str | None]] = field(default_factory=dict)
    write_bytes: int = 0
    journal_bytes: int = 0

    def before_write(self, path: Path, content: bytes | None) -> None:
        path = _absolute_path(path)
        if not path.is_relative_to(self.staged):
            return
        name = path.relative_to(self.staged).as_posix()
        self.images.setdefault(name, set()).add(digest(content) if content is not None else None)
        if content is None:
            return
        self.write_bytes += len(content)
        if path.suffix != ".md" or name in self.journal.before:
            return
        # A live file's inode and timestamps do not yet exist. Reserve their
        # maximum decimal widths (Windows may use a 128-bit file identity).
        record = self.journal.record
        if not self.journal_bytes:
            record["status"] = "committed"  # longest terminal state
            self.journal_bytes = len(canonical_bytes(record))
        if name not in record["pages"]:
            self.journal_bytes += len(canonical_bytes(name)) - 1 + 3 + bool(record["pages"])
        else:
            self.journal_bytes += 1  # another postimage in this page's array
        identity = [record["wiki_identity"][0], 2**128 - 1, 0o177777, len(content), 2**64 - 1, 2**64 - 1]
        row = self.journal._record_page(name, content, identity)
        self.journal_bytes += len(canonical_bytes(row)) - 1
        _bound("journal reserved bytes", self.journal_bytes, MAX_FILE)

    def after_write(self, path: Path, content: bytes | None) -> None:
        pass


@contextmanager
def preflight_sync_pages(live_wiki: Path, staged_wiki: Path, snapshot, manifest):
    """Bind the staged writer to the real baseline, policy, source paths and owner."""
    live, staged = _absolute_path(live_wiki), _absolute_path(staged_wiki)
    if staged.is_relative_to(live) or live.is_relative_to(staged):
        raise SyncRecoveryError("The sync preview must be outside the live wiki")
    observer = _StagedWrites(staged, NewPageJournal(live, snapshot, manifest))
    token = ACTIVE_SYNC_JOURNAL.set(observer)
    try:
        yield observer
    finally:
        ACTIVE_SYNC_JOURNAL.reset(token)


def check_sync_capacity(live_wiki: Path, staged_wiki: Path, plan, ledger):
    """Complete and independently reload the disposable tree before live publication.

    Only the durable native plan enters this check. Optional analysis captures
    have their own bounded, best-effort writer after a successful publication.
    """
    from .knowledge_storage_lifecycle import _committed_inputs
    from .maintenance_protocol import check_planned_recovery, _recovery_parent, WikiWriteBasis
    from .maintenance_recovery import _Destinations, planned_recovery_bytes
    from .validation import is_portable_relative_path

    live, staged = _absolute_path(live_wiki), _absolute_path(staged_wiki)
    observer, basis = ACTIVE_SYNC_JOURNAL.get(), ACTIVE_WRITE_BASIS.get()
    if (not isinstance(observer, _StagedWrites) or observer.staged != staged
            or observer.journal.root != live or (basis is not None and basis.root != staged)
            or (basis is None) != (plan.maintenance_adoption is None)):
        raise SyncRecoveryError("Sync capacity checks require the matching isolated preview")
    if basis is not None and not isinstance(basis, WikiWriteBasis):
        raise SyncRecoveryError("An adopted preview requires complete recovery inputs")
    check_planned_recovery(live, plan, basis, ledger)
    artifacts = (*plan.storage_objects, plan.surface_index, plan.knowledge_index, plan.manifest)
    staged_bytes = sum(len(write.content) for write in artifacts if write.needs_write)
    staged_bytes += sum(map(len, ledger.values()))
    _check_space((staged, staged_bytes * (2 if basis is not None else 1)))
    for name, raw in ledger.items():
        if name != DEFAULT_LAYOUT.governance:
            raise SyncRecoveryError("Unexpected governance target in the sync preview")
        path = staged / name
        previous = read_guarded(path, MAX_FILE).content if path.exists() else None
        if previous != raw:
            atomic_write_guarded_bytes(path, raw, expected_existing=previous)
    for artifact in artifacts:
        name = artifact.relative_path
        if not is_portable_relative_path(name) or _absolute_path(artifact.path) != live / name:
            raise SyncRecoveryError("Unexpected artifact target in the sync preview")
        if artifact.needs_write:
            path = staged / name
            ensure_guarded_directory(path.parent)
            atomic_write_guarded_bytes(path, artifact.content, expected_existing=artifact.previous_content)

    # A copied file can lose a hard link or inherit different directory access.
    # Check live destinations without creating the proposed paths there.
    targets = _Destinations()
    for name in observer.images:
        targets.check(live / name, replace=True)
    allocations = [(live, observer.write_bytes)]
    if observer.journal_bytes:
        journal_base = _journal_base(live)
        targets.check(journal_base / observer.journal.record["transaction_id"], exclusive=True)
        # Atomic replacement can require the old and new journal simultaneously.
        allocations.append((journal_base, observer.journal.written_bytes + 2 * observer.journal_bytes))
    if basis is not None and basis.changed:
        recovery_bytes = planned_recovery_bytes(live, json.loads(plan.maintenance_adoption.content), basis, observer.images)
        allocations.append((_recovery_parent(live), recovery_bytes))
        # Adopted live writes are appended to the operation's private spool.
        allocations.append((Path(tempfile.gettempdir()), observer.write_bytes))
    _check_space(*allocations)
    try:
        return _committed_inputs(staged)
    except (ValueError, OSError) as exc:
        raise SyncRecoveryError(
            f"Proposed native storage failed verification: {exc}. "
            "Restore the last valid wiki or review storage maintenance before retrying."
        ) from exc


@contextmanager
def capture_new_sync_pages(wiki_dir, snapshot, manifest=None):
    """Retain rejected writes; never repair them implicitly."""
    journal = NewPageJournal(_absolute_path(wiki_dir), snapshot, manifest)
    token = ACTIVE_SYNC_JOURNAL.set(journal)
    try:
        yield
    except BaseException:
        if journal.record["pages"]:
            journal.record["status"] = "rejected"
            try:
                journal._persist()
                assert journal.directory is not None
                expected = digest(canonical_bytes(journal.record))
                emit(
                    json.dumps(
                        {
                            "new_page_recovery": {
                                "recovery_dir": str(journal.directory),
                                "expected_journal_hash": expected,
                                "argv": [
                                    "llm-wiki",
                                    "maintenance",
                                    "recover-new-pages",
                                    "--wiki-dir",
                                    str(journal.root),
                                    "--recovery-dir",
                                    str(journal.directory),
                                    "--expected-journal-hash",
                                    expected,
                                    "--dry-run",
                                ],
                            }
                        },
                        ensure_ascii=False,
                    ),
                    stream="stderr",
                )
            except (ValueError, OSError) as exc:
                emit(f"New-page recovery journal unavailable: {exc}", stream="stderr")
        raise
    else:
        if journal.record["pages"]:
            journal.record["status"] = "committed"
            try:
                journal._persist()
                journal.discard_committed()
            except (ValueError, OSError) as exc:
                emit(
                    f"Sync completed; private new-page scratch retained: {exc}",
                    stream="stderr",
                )
    finally:
        ACTIVE_SYNC_JOURNAL.reset(token)


def recover_new_sync_pages(
    wiki_dir, *, recovery_dir, expected_journal_hash, dry_run=False
):
    """Remove only unchanged transaction-created pages, preserving postimages."""
    root, directory = _absolute_path(wiki_dir), _absolute_path(recovery_dir)
    if type(dry_run) is not bool or directory == root or directory.is_relative_to(root):
        raise SyncRecoveryError(
            "Sync recovery requires a boolean dry-run and an external recovery directory"
        )
    raw = read_guarded(directory / "sync-recovery.json", MAX_FILE).content
    if (
        not isinstance(expected_journal_hash, str)
        or not re.fullmatch(r"sha256:[0-9a-f]{64}", expected_journal_hash)
        or digest(raw) != expected_journal_hash
    ):
        raise SyncRecoveryError(
            "Sync recovery journal differs from the rejection-bound hash"
        )
    record = json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant)
    fields = {
        "schema_version",
        "transaction_id",
        "status",
        "wiki_root",
        "wiki_identity",
        "anchors",
        "preexisting_pages",
        "source_paths",
        "policy_inputs",
        "pages",
    }
    if (
        not isinstance(record, dict)
        or set(record) != fields
        or record["schema_version"] != SCHEMA
        or record["status"] != "rejected"
    ):
        raise SyncRecoveryError("Sync recovery requires a rejected transaction journal")
    if (
        not isinstance(record["wiki_identity"], list)
        or len(record["wiki_identity"]) != 2
        or any(type(value) is not int for value in record["wiki_identity"])
        or record["wiki_root"] != str(root)
        or record["wiki_identity"] != _root_identity(root)
    ):
        raise SyncRecoveryError("Sync recovery belongs to another wiki identity")
    if (
        not isinstance(record["pages"], dict)
        or not 1 <= len(record["pages"]) <= MAX_PAGES
    ):
        raise SyncRecoveryError("Sync recovery page inventory is invalid")
    if not isinstance(record["preexisting_pages"], list) or not isinstance(
        record["source_paths"], list
    ):
        raise SyncRecoveryError("Sync recovery baseline is invalid")
    try:
        transaction = UUID(record["transaction_id"])
        if transaction.version != 4 or str(transaction) != record["transaction_id"]:
            raise SyncRecoveryError("transaction identity is not canonical")
        for key in ("preexisting_pages", "source_paths"):
            values = record[key]
            if (
                len(values) > MAX_PAGES
                or any(not isinstance(value, str) for value in values)
                or len(set(values)) != len(values)
            ):
                raise SyncRecoveryError("baseline inventory is invalid")
        for rows in record["pages"].values():
            if not isinstance(rows, list) or not rows or len(rows) > MAX_PAGES:
                raise SyncRecoveryError("postimage inventory is invalid")
            for row in rows:
                if not isinstance(row, dict) or set(row) != {
                    "hash",
                    "bytes",
                    "identity",
                }:
                    raise SyncRecoveryError("postimage fields are invalid")
                if (
                    not isinstance(row["hash"], str)
                    or not re.fullmatch(r"sha256:[0-9a-f]{64}", row["hash"])
                    or type(row["bytes"]) is not int
                    or not 0 <= row["bytes"] <= MAX_FILE
                ):
                    raise SyncRecoveryError("postimage commitment is invalid")
                identity = row["identity"]
                if identity is not None and (
                    not isinstance(identity, list)
                    or len(identity) != 6
                    or any(type(value) is not int for value in identity)
                ):
                    raise SyncRecoveryError("postimage identity is invalid")
    except (ValueError, TypeError, AttributeError) as exc:
        raise SyncRecoveryError(f"Invalid sync recovery journal: {exc}") from exc
    with governance_writer_lock(root), storage_writer_lock(root):
        policy_inputs = record["policy_inputs"]
        if not isinstance(policy_inputs, dict) or len(policy_inputs) > MAX_PAGES:
            raise SyncRecoveryError("Sync recovery selection commitments are invalid")
        policy_observations = {}
        for name, expected in policy_inputs.items():
            policy = Path(name)
            if not policy.is_absolute():
                raise SyncRecoveryError(
                    "Sync recovery selection paths must be native absolute paths"
                )
            _safe(policy)
            observation = read_guarded(policy, MAX_FILE) if policy.exists() else None
            current = digest(observation.content) if observation is not None else None
            if current != expected:
                raise SyncRecoveryError(
                    "Source selection changed since the rejected sync"
                )
            policy_observations[policy] = observation
        authority = _authority(root)
        if {
            name: digest(row.content) if row is not None else None
            for name, row in authority.items()
        } != record["anchors"]:
            raise SyncRecoveryError(
                "Sync recovery cannot replace changed committed authority"
            )
        from .sync_manifest import SyncManifest

        manifest = (
            SyncManifest.load(root)
            if record["anchors"][DEFAULT_LAYOUT.manifest] is not None
            else None
        )
        owned = _owned_pages(manifest)
        planned = []
        total = 0
        for name, rows in sorted(record["pages"].items()):
            name = _page(name)
            path = root / name
            _safe(path)
            if (
                name in record["preexisting_pages"]
                or name in owned
                or str(path) in record["source_paths"]
            ):
                raise SyncRecoveryError(
                    "Sync recovery refuses preexisting or source-owned pages"
                )
            if (
                not isinstance(rows, list)
                or not rows
                or any(not isinstance(row, dict) for row in rows)
            ):
                raise SyncRecoveryError("Sync recovery postimage inventory is invalid")
            if not path.exists() and not any(
                row.get("identity") is not None for row in rows
            ):
                continue
            actual = read_guarded(path, MAX_FILE)
            total += len(actual.content)
            if total > MAX_BYTES:
                raise SyncRecoveryError(
                    "Sync recovery postimages exceed their byte bound"
                )
            if not any(
                row.get("identity") == list(actual.identity)
                and row.get("hash") == digest(actual.content)
                and row.get("bytes") == len(actual.content)
                for row in rows
            ):
                raise SyncRecoveryError(
                    f"Sync recovery refuses edited or replaced page: {name}"
                )
            backup = directory / (digest(actual.content)[7:] + ".bin")
            if read_guarded(backup, MAX_FILE).content != actual.content:
                raise SyncRecoveryError("Sync recovery postimage backup differs")
            planned.append((path, actual))
        if not dry_run:
            removed = 0
            try:
                for path, page_observation in planned:
                    if _root_identity(root) != record["wiki_identity"]:
                        raise SyncRecoveryError(
                            "Wiki identity changed during sync recovery"
                        )
                    # Check identities without repeatedly hashing large roots.
                    observations = {root / name: row for name, row in authority.items()}
                    observations.update(policy_observations)
                    for anchor, observation in observations.items():
                        _safe(anchor)
                        if observation is None:
                            if anchor.exists():
                                raise SyncRecoveryError(
                                    "Committed authority changed during sync recovery"
                                )
                        elif (
                            _identity(fresh_no_follow_stat(anchor))
                            != observation.identity
                        ):
                            raise SyncRecoveryError(
                                "Committed authority changed during sync recovery"
                            )
                    _safe(path)
                    metadata = fresh_no_follow_stat(path)
                    if (
                        metadata.st_nlink != 1
                        or _identity(metadata) != page_observation.identity
                    ):
                        raise SyncRecoveryError(
                            "New page changed after recovery preflight"
                        )
                    unlink_guarded_bytes(path, expected=page_observation.content)
                    removed += 1
                if _anchors(root) != record["anchors"]:
                    raise SyncRecoveryError(
                        "Committed authority changed during sync recovery"
                    )
            except (OSError, ValueError) as exc:
                raise SyncRecoveryError(
                    f"Recovery stopped after {removed} page(s); postimages remain at {directory}: {exc}"
                ) from exc
        return {
            "schema_version": SCHEMA,
            "ok": True,
            "dry_run": dry_run,
            "transaction_id": record["transaction_id"],
            "pages": [p.relative_to(root).as_posix() for p, _ in planned],
            "recovery_dir": str(directory),
            "retry_requires_sync": True,
            "atomic": False,
            "whole_snapshot_validated": False,
            "qualification": "Only unchanged new pages are removed; existing prose and committed authority are not restored. Postimages remain in the recovery directory.",
        }

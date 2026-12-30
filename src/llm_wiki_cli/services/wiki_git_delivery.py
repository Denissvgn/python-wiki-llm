"""Read-only completeness of an owned native snapshot under effective Git policy."""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from contextlib import suppress
from dataclasses import dataclass
import hashlib
from io import BufferedReader
import os
from pathlib import Path
import re
import subprocess
from threading import Event, Thread
from time import monotonic
from typing import Any, NamedTuple, cast

from llm_wiki_engine.host import current_host
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_loader import KnowledgeLoadResult
from llm_wiki_engine.knowledge_storage import (
    GIT_FAILURE_BYTES, GIT_WARNING_BYTES, MAX_EXPANDED_BYTES, MAX_READ_OBJECTS, KnowledgeStorageError,
)
from llm_wiki_engine.knowledge_storage_diagnostics import (
    GIT_SECONDS, _git, _git_call, inspect_git_range, nearly_reached, storage_capacity,
)
from llm_wiki_engine.knowledge_storage_lifecycle import _committed_inputs
from llm_wiki_engine.knowledge_storage_io import _absolute_path, StorageReadSession
from llm_wiki_engine.knowledge_governance import GOVERNANCE_FILENAME
from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME
from llm_wiki_engine.validation import is_portable_relative_path
from .wiki_git_policy import _git_environment, classify_wiki_git_policy, WikiGitDisposition

# The store has the same limits, so a wiki that it accepts can also be delivered.
MAX_DELIVERY_FILES = MAX_READ_OBJECTS
MAX_DELIVERY_BYTES = MAX_EXPANDED_BYTES
# For lists of paths and object IDs. The index of the whole repository is one.
MAX_GIT_METADATA_BYTES = 64 * 1024 * 1024
SAMPLE_LIMIT = 20
_PIECE_BYTES = 1024 * 1024
_OID = re.compile(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_IndexEntries = dict[bytes, list[tuple[bytes, bytes, bytes]]]
_Index = tuple[bytes, _IndexEntries]


@dataclass(frozen=True)
class GitDelivery:
    """Explicit outgoing commits for a handoff, separate from ordinary sync."""

    base: str
    head: str


class _RequiredSnapshot(NamedTuple):
    expected: dict[str, bytes]
    markdown: set[str]
    absent: set[str]


def _command(
    root: Path,
    arguments: list[str],
    *,
    data: bytes | None = None,
    maximum: int = MAX_GIT_METADATA_BYTES,
) -> tuple[int, bytes]:
    return _git(
        root,
        arguments,
        input_bytes=data,
        maximum=maximum,
        environment=_git_environment(preserve_index=True),
    )


def _ignored(root: Path, paths: list[str]) -> set[str]:
    probes = {
        (("./" + path) if path.startswith(":") else path).encode("utf-8"): path
        for path in paths
    }
    _check_limit("path metadata bytes", sum(len(path) + 1 for path in probes), MAX_GIT_METADATA_BYTES)
    code, output = _command(
        root,
        ["check-ignore", "--no-index", "-z", "--stdin"],
        data=b"\0".join(probes) + b"\0",
    )
    if code not in {0, 1} or (output and not output.endswith(b"\0")):
        raise KnowledgeStorageError(
            "git", "ignore policy inspection failed", code="git-delivery-indeterminate"
        )
    rows = output[:-1].split(b"\0") if output else []
    if (
        any(path not in probes for path in rows)
        or len(rows) != len(set(rows))
        or bool(rows) != (code == 0)
    ):
        raise KnowledgeStorageError(
            "git",
            "ignore policy result is incomplete",
            code="git-delivery-indeterminate",
        )
    return {probes[path] for path in rows}


def _cached_paths(root: Path, tree: str, entries: _IndexEntries) -> set[bytes]:
    """Return real additions and changes relative to a tree, with no worktree diff."""
    code, raw = _command(root, [
        "diff-index", "--cached", "--ita-invisible-in-index", "--no-ext-diff", "--no-textconv",
        "--no-renames", "--ignore-submodules=none", "--name-only", "--diff-filter=AMT", "-z", tree, "--",
    ])
    paths = raw[:-1].split(b"\0") if raw else []
    present = set(paths)
    if code or (raw and not raw.endswith(b"\0")) or len(present) != len(paths) or not present <= entries.keys():
        raise KnowledgeStorageError("git", "staged changes could not be verified", code="git-delivery-indeterminate")
    return present


def _index(root: Path, *, staged: bool = False) -> _Index:
    code, output = _command(root, ["ls-files", "--stage", "-z"])
    if code or (output and not output.endswith(b"\0")):
        raise KnowledgeStorageError(
            "git", "index inspection failed", code="git-delivery-indeterminate"
        )
    entries: _IndexEntries = {}
    for row in output[:-1].split(b"\0") if output else []:
        head, separator, name = row.partition(b"\t")
        fields = head.split(b" ")
        if (
            not separator
            or not name
            or len(fields) != 3
            or fields[0] not in {b"100644", b"100755", b"120000", b"160000"}
            or not _OID.fullmatch(fields[1])
            or fields[2] not in {b"0", b"1", b"2", b"3"}
        ):
            raise KnowledgeStorageError(
                "git", "invalid index entry", code="git-delivery-indeterminate"
            )
        entries.setdefault(name, []).append((fields[0], fields[1], fields[2]))
    if staged:
        # ls-files shows identical rows for an intent-to-add placeholder and a
        # genuine empty blob. Compare against Git's empty tree so the proof also
        # covers unchanged paths and unborn repositories. No object is written.
        code, raw = _command(root, ["hash-object", "-t", "tree", "--no-filters", "--stdin"])
        tree = raw.removesuffix(b"\n")
        if code or not _OID.fullmatch(tree):
            raise KnowledgeStorageError("git", "empty tree ID unavailable", code="git-delivery-indeterminate")
        present = _cached_paths(root, tree.decode("ascii"), entries)
        entries = {
            path: rows for path, rows in entries.items()
            if path in present or len(rows) != 1 or rows[0][2] != b"0"
        }
    return output, entries


def _unreadable(message: str) -> KnowledgeStorageError:
    return KnowledgeStorageError("git", message, code="git-delivery-indeterminate")


def _read_blobs(
    root: Path, identities: Collection[bytes], visit: Callable[[bytes, bytes, bytes | None], None],
    keep: Mapping[bytes, int],
) -> None:
    """Pass each staged object to *visit*: its ID, the SHA-256 of its content, and the content or None.

    The content is only kept for the objects in *keep*, up to the size given there.
    Git sends one object after the other, so a large wiki needs little memory.
    It can also send an object that is cut short or altered. So the content of
    each object is compared with its ID.
    """
    if not identities:
        return
    ordered = sorted(identities)
    command, environment = _git_call(root, ["cat-file", "--batch"], _git_environment(preserve_index=True))
    finished, stalled = Event(), Event()
    received = [monotonic()]
    with current_host().popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, env=environment) as process:
        assert process.stdin is not None and process.stdout is not None
        stdin, stdout = process.stdin, cast(BufferedReader, process.stdout)

        def ask() -> None:
            with suppress(OSError, ValueError):
                stdin.write(b"\n".join(ordered) + b"\n")
                stdin.close()

        def watch() -> None:
            while not finished.wait(min(1, GIT_SECONDS / 4)):
                if monotonic() - received[0] > GIT_SECONDS:
                    stalled.set()
                    process.kill()
                    return

        def read(size: int) -> bytes:
            piece = stdout.read1(size)  # What has arrived, not everything that is asked for.
            received[0] = monotonic()
            if not piece:
                raise _unreadable("the staged objects are incomplete")
            return piece

        workers = [Thread(target=ask, daemon=True), Thread(target=watch, daemon=True)]
        for worker in workers:
            worker.start()
        try:
            total = 0
            for identity in ordered:
                fields = stdout.readline(256).split()
                received[0] = monotonic()
                if len(fields) != 3 or fields[:2] != [identity, b"blob"] or not fields[2].isdigit():
                    raise _unreadable(f"staged object {identity.decode('ascii')} is not an available blob")
                size = int(fields[2])
                total += size
                _check_limit("staged blob bytes", total, MAX_DELIVERY_BYTES)
                proof = hashlib.new("sha1" if len(identity) == 40 else "sha256", b"blob %d\0" % size, usedforsecurity=False)
                content, pieces = hashlib.sha256(), []
                kept = size <= keep.get(identity, -1)
                while size:
                    piece = read(min(size, _PIECE_BYTES))
                    size -= len(piece)
                    proof.update(piece)
                    content.update(piece)
                    if kept:
                        pieces.append(piece)
                if read(1) != b"\n" or proof.hexdigest().encode("ascii") != identity:
                    raise _unreadable(f"staged object {identity.decode('ascii')} is damaged. Check it with 'git fsck'")
                visit(identity, content.digest(), b"".join(pieces) if kept else None)
            if stdout.read(1) or process.wait(timeout=GIT_SECONDS):
                raise _unreadable("Git sent more than the staged objects or failed")
        except (KnowledgeStorageError, subprocess.TimeoutExpired) as exc:
            if stalled.is_set() or isinstance(exc, subprocess.TimeoutExpired):
                raise _unreadable(f"Git sent nothing for {GIT_SECONDS} seconds") from exc
            raise
        finally:
            finished.set()
            process.kill()  # Nothing happens if it has ended.
            for worker in workers:
                worker.join(timeout=2)


def _require_absent_authority(root: Path, paths: set[str]) -> None:
    for path in paths:
        try:
            (root / path).lstat()
        except FileNotFoundError:
            continue
        raise KnowledgeStorageError(
            "authority",
            "native authority appeared during inspection",
            code="git-delivery-mutation",
        )


def _require_local_objects(root: Path) -> None:
    code, partial = _command(
        root,
        [
            "config",
            "--includes",
            "--name-only",
            "--get-regexp",
            r"(^extensions\.partialclone$|^remote\..*\.promisor$)",
        ],
    )
    if code not in {0, 1} or partial.strip():
        raise KnowledgeStorageError(
            "git",
            "staged proof requires a complete local object database",
            code="git-delivery-indeterminate",
        )


def _same_markdown(staged: bytes, current: bytes) -> bool:
    """Compare two pages without their line endings, which Git can change."""
    try:
        return decode_markdown_bytes(staged) == decode_markdown_bytes(current)
    except (ValueError, UnicodeError):
        return False


def _staged(
    root: Path, expected: Mapping[str, bytes], markdown: set[str], absent: set[str], *, index: _Index | None = None,
):
    _require_local_objects(root)
    index = _index(root, staged=True) if index is None else index
    _, entries = index
    unexpected = sorted(path for path in absent if path.encode("utf-8") in entries)
    paths: dict[bytes, list[str]] = {}
    pages: dict[bytes, int] = {}
    missing: list[str] = []
    mismatched: list[str] = []
    for path in expected:
        rows = entries.get(path.encode("utf-8"), [])
        if not rows:
            missing.append(path)
        elif (
            len(rows) != 1
            or rows[0][0] not in {b"100644", b"100755"}
            or rows[0][2] != b"0"
        ):
            mismatched.append(path)
        else:
            paths.setdefault(rows[0][1], []).append(path)
            if path in markdown:
                # Other line endings or another encoding make no page more than three times as large.
                pages[rows[0][1]] = max(pages.get(rows[0][1], 0), 3 * len(expected[path]))

    def compare(identity: bytes, digest: bytes, content: bytes | None) -> None:
        for path in paths[identity]:
            if digest != hashlib.sha256(expected[path]).digest() and not (
                    path in markdown and content is not None and _same_markdown(content, expected[path])):
                mismatched.append(path)

    _read_blobs(root, paths, compare, pages)
    return index, {
        "status": "incomplete" if missing or mismatched or unexpected else "complete",
        "missing": len(missing),
        "mismatched": len(mismatched),
        "missing_samples": sorted(missing)[:SAMPLE_LIMIT],
        "mismatched_samples": sorted(mismatched)[:SAMPLE_LIMIT],
        "unexpected": len(unexpected),
        "unexpected_samples": unexpected[:SAMPLE_LIMIT],
    }


def _check_limit(quantity: str, actual: int, limit: int = 0) -> None:
    if actual > limit:
        raise KnowledgeStorageError("git", f"{quantity} {actual}, limit {limit}", code="git-delivery-limit")


def _delivery_name(path: str) -> str:
    if not is_portable_relative_path(path):
        raise KnowledgeStorageError("git", "invalid relative path in the proposed wiki")
    return path


def _assets(state: KnowledgeLoadResult) -> set[str]:
    if state.knowledge is None or state.surface is None:
        raise KnowledgeStorageError("git", "a verified proposal is required")
    return {_delivery_name(name) for name in state.surface["assets"]["referenced"]}


def _required_snapshot(prefix: Path, state: KnowledgeLoadResult, session: StorageReadSession) -> _RequiredSnapshot:
    """Read each referenced asset in the same bounded session as native files."""
    assets = _assets(state)
    assert state.knowledge is not None
    _check_limit("required files", len(session.observations.keys() | assets), MAX_DELIVERY_FILES)
    size = sum(len(row.content) for row in session.observations.values())
    _check_limit("required bytes", size, MAX_DELIVERY_BYTES)
    for relative in sorted(assets - session.observations.keys()):
        try:
            asset_size = _absolute_path(session.root / relative).stat().st_size
            _check_limit("required bytes", size + asset_size, MAX_DELIVERY_BYTES)
            size += len(session.read(relative, MAX_DELIVERY_BYTES - size))
        except OSError as exc:
            raise KnowledgeStorageError("asset", f"referenced asset {relative!r} is unavailable",
                                        code="storage-missing") from exc
        except KnowledgeStorageError as exc:
            raise KnowledgeStorageError(
                "asset", f"referenced asset {relative!r} after {size} required bytes: {exc.message}",
                code="git-delivery-limit" if exc.code == "storage-limit" else exc.code,
            ) from exc
    expected = {
        (prefix / relative).as_posix(): row.content
        for relative, row in session.observations.items()
    }
    absent = {
        (prefix / name).as_posix()
        for name in (ADOPTION_FILENAME, GOVERNANCE_FILENAME)
        if name not in session.observations
    }
    markdown = {(prefix / concept.document.canonical_path).as_posix() for concept in state.knowledge.concepts}
    return _RequiredSnapshot(expected, markdown, absent)


def _head(repository: Path) -> str | None:
    code, raw = _command(repository, ["rev-parse", "--verify", "--quiet", "HEAD"])
    if not code and _OID.fullmatch(raw.removesuffix(b"\n")):
        return raw.strip().decode("ascii")
    # A new repository can have neither an index nor a first commit. A
    # damaged checked-out commit must never receive this exemption.
    code, branch = _command(repository, ["symbolic-ref", "--quiet", "HEAD"])
    if not code and branch.startswith(b"refs/heads/"):
        ref = branch.removesuffix(b"\n").decode("utf-8")
        if _command(repository, ["show-ref", "--verify", "--quiet", ref])[0] == 1:
            return None
    raise KnowledgeStorageError("git", "HEAD could not be verified")


def _proposal_index(repository: Path, head: str | None, *, staged: bool) -> _Index:
    if head is not None or "GIT_INDEX_FILE" in _git_environment(preserve_index=True):
        code, raw = _command(repository, ["rev-parse", "--git-path", "index"])
        if code or not (repository / raw.removesuffix(b"\n").decode("utf-8")).is_file():
            raise KnowledgeStorageError("git", "active index is unavailable")
    before, entries = _index(repository, staged=staged)
    if staged:
        # An ordinary sync finishes a merge before anything is staged.
        _check_limit("unresolved index paths", sum(
            len(rows) != 1 or rows[0][2] != b"0" for rows in entries.values()
        ))
    return before, entries


def _outgoing_blobs(repository: Path, head: str, entries: _IndexEntries) -> frozenset[bytes]:
    """Include added and changed blobs even when outside the wiki."""
    paths = _cached_paths(repository, head, entries)
    return frozenset(entries[path][0][1] for path in paths if entries[path][0][0] != b"160000")


def _check_blob(name: str, size: int, warnings: list[str]) -> None:
    if size >= GIT_FAILURE_BYTES:
        raise KnowledgeStorageError(
            "git", f"blob {name!r} is {size} bytes, exclusive limit {GIT_FAILURE_BYTES}. "
            "Keep a recovery reference and correct the oversized content in every outgoing commit",
            code="git-delivery-limit",
        )
    if size > GIT_WARNING_BYTES:
        warnings.append(f"Git blob {name!r} is {size} bytes, above the warning threshold {GIT_WARNING_BYTES}.")


def _capacity_warnings(state: KnowledgeLoadResult, sizes: list[int], *, count_files: bool) -> list[str]:
    statistics = state.validated_artifacts.storage_statistics if state.validated_artifacts is not None else {}
    return [f"The wiki uses {row['percent']} % of a limit: {row['quantity']} {row['used']}, limit {row['limit']}. sync stops at the "
            "limit. To make room, leave out sources that need no pages, with a source selection."
            for row in nearly_reached(storage_capacity(statistics, sizes, count_files=count_files))]


def _check_handoff(
    repository: Path, prefix: Path, session: StorageReadSession, snapshot: _RequiredSnapshot, index: _Index,
    delivery: GitDelivery, warnings: list[str],
) -> None:
    expected, markdown, absent = snapshot
    _, entries = index
    environment = _git_environment(preserve_index=True)
    # Inspect the actual commit DAG, including any otherwise hidden parents.
    environment.pop("GIT_SHALLOW_FILE", None)
    environment["GIT_GRAFT_FILE"] = os.devnull
    report = inspect_git_range(
        repository, base=delivery.base, head=delivery.head, environment=environment,
        staged_blobs=_outgoing_blobs(repository, delivery.head, entries),
    )
    if not report["complete"]:
        raise KnowledgeStorageError("git", report["error"]["message"], code="git-check-incomplete")
    if (report["base_commit"], report["head_commit"]) != (delivery.base, delivery.head):
        raise KnowledgeStorageError("git", "outgoing commits differ from the requested identities")
    for blob in (*report["failures"], *report["warnings"]):
        _check_blob(blob["object_id"], blob["bytes"], warnings)

    # The validated session enumerates required *current* files. A retired
    # page still present in the index cannot be detected from them alone.
    start = b"" if prefix == Path(".") else prefix.as_posix().encode("utf-8") + b"/"
    unexpected = set(absent)
    for raw in entries:
        if not raw.startswith(start):
            continue
        path = raw.decode("utf-8")
        if path not in expected:
            relative = _delivery_name(raw[len(start):].decode("utf-8"))
            if not _absolute_path(session.root / relative).is_file():
                unexpected.add(path)
    _, status = _staged(repository, expected, markdown, unexpected, index=index)
    for quantity in ("missing", "mismatched", "unexpected"):
        _check_limit(f"{quantity} staged files", status[quantity])


def _check_proposal(
    live: Path, state: KnowledgeLoadResult, session: StorageReadSession, delivery: GitDelivery | None,
) -> tuple[str, ...]:
    if delivery is not None and (
        not isinstance(delivery, GitDelivery)
        or any(not isinstance(oid, str) or not _OID.fullmatch(oid.encode("utf-8"))
               for oid in (delivery.base, delivery.head))
    ):
        raise KnowledgeStorageError("git", "explicit full base and head commit IDs are required")
    cwd = next(directory for directory in (live, *live.parents) if directory.is_dir())
    policy = classify_wiki_git_policy(live, cwd=cwd)
    repository = policy.repository_root
    if repository is None or policy.disposition == WikiGitDisposition.INDETERMINATE:
        if (delivery is None and policy.reason in {"not-repository", "git-unavailable"}
                and not any((parent / ".git").exists() for parent in (cwd, *cwd.parents))):
            session.recheck()
            return tuple(_capacity_warnings(state, [len(row.content) for row in session.observations.values()], count_files=False))
        raise KnowledgeStorageError("git", f"target repository is indeterminate ({policy.reason})")

    if delivery is not None:
        _require_local_objects(repository)
    head = _head(repository)
    if delivery is not None and head != delivery.head:
        raise KnowledgeStorageError("git", "requested head differs from the checked-out HEAD")
    prefix = live.relative_to(repository)
    absent_authority = {ADOPTION_FILENAME, GOVERNANCE_FILENAME} - session.observations.keys()
    _require_absent_authority(session.root, absent_authority)
    names = session.observations.keys() | _assets(state)
    paths = sorted((prefix / name).as_posix() for name in names)
    ignored = _ignored(repository, paths)
    index = _proposal_index(repository, head, staged=delivery is not None)
    _, entries = index
    warnings: list[str] = []
    local_only = delivery is None and len(ignored) == len(paths)
    if local_only:
        # A new ignore rule cannot turn a tracked wiki into a local-only one,
        # even if a pending deletion has removed it from the active index.
        start = b"" if prefix == Path(".") else prefix.as_posix().encode("utf-8") + b"/"
        _check_limit("ignored tracked index paths", sum(path.startswith(start) for path in entries))
        if head:
            _require_local_objects(repository)
            args = ["ls-tree", "-r", "--name-only", "-z", head, "--"]
            if prefix != Path("."):
                args.append(":(literal)" + prefix.as_posix())
            code, tracked = _command(repository, args)
            if code or (tracked and not tracked.endswith(b"\0")):
                raise KnowledgeStorageError("git", "tracked wiki paths could not be verified")
            _check_limit("ignored tracked HEAD paths", tracked.count(b"\0"))
    else:
        _check_limit("ignored required files", len(ignored))
        _check_limit("ineligible index paths", sum(
            any(mode not in {b"100644", b"100755"} for mode, _, _ in rows)
            for path in paths if (rows := entries.get(path.encode("utf-8")))
        ))
        snapshot = _required_snapshot(prefix, state, session)
        for path, content in snapshot.expected.items():
            _check_blob(path, len(content), warnings)
        if delivery is not None:
            _check_handoff(repository, prefix, session, snapshot, index, delivery, warnings)
    if (ignored != _ignored(repository, paths) or index != _proposal_index(repository, head, staged=delivery is not None)
            or head != _head(repository)):
        raise KnowledgeStorageError("git", "Git policy, index or HEAD changed", code="git-delivery-mutation")
    session.recheck()
    _require_absent_authority(session.root, absent_authority)
    sizes = [len(row.content) for row in session.observations.values()]
    return *warnings, *_capacity_warnings(state, sizes, count_files=not local_only)


def check_proposed_delivery(
    live_wiki: str | Path, state: KnowledgeLoadResult, session: StorageReadSession, *,
    delivery: GitDelivery | None = None,
) -> tuple[str, ...]:
    """Check a private proposal against the live target's Git policy without writes.

    Ordinary sync need not have staged future files. An explicit handoff also
    proves the actual index and all outgoing Git objects against pinned commits.
    No upstream or default branch is inferred.
    """
    try:
        return _check_proposal(_absolute_path(Path(live_wiki)), state, session, delivery)
    except (OSError, ValueError, RuntimeError) as exc:
        raise KnowledgeStorageError(
            "Git delivery", f"{exc}. Preserve the accepted wiki, verify the target policy, "
            "index and local objects, then retry.", code=getattr(exc, "code", "git-delivery-indeterminate"),
        ) from exc


def inspect_wiki_git_delivery(
    wiki_dir: str | Path, *, staged: bool = False
) -> dict[str, Any]:
    """Check every required native file; an explicit staged check gates handoff.

    Ignore policy alone never proves index completeness. Markdown newline
    normalization is allowed; native commitments and binary objects must retain
    exact bytes. No source inventory, setup, Git writes or network calls occur.
    """
    if type(staged) is not bool:
        raise KnowledgeStorageError("staged", "must be a boolean")
    result: dict[str, Any] = {
        "schema_version": "llm-wiki-git-delivery/v1",
        "delivery_state": "indeterminate",
        "reason": "not-inspected",
        "scope": "required-native-snapshot-files",
        "required_files": 0,
        "eligible_files": 0,
        "ignored_files": 0,
        "ignored_samples": [],
        "staged": {"status": "not-checked"},
        "read_only": True,
        "full_inventory_performed": False,
        "network_used": False,
        "ok": False,
    }
    try:
        root = _absolute_path(Path(wiki_dir))
        policy = classify_wiki_git_policy(root)
        if policy.repository_root is None or policy.wiki_path is None:
            result["reason"] = policy.reason
            if staged:
                result["staged"] = {"status": "indeterminate"}
            return result
        repository = policy.repository_root
        state, session, _ = _committed_inputs(root)
        expected, markdown, absent = _required_snapshot(root.relative_to(repository), state, session)
        _require_absent_authority(repository, absent)
        paths = sorted(expected)
        ignored = _ignored(repository, paths)
        delivery = (
            "git-eligible"
            if not ignored
            else "local-only"
            if len(ignored) == len(paths)
            else "mixed"
        )
        result.update(
            delivery_state=delivery,
            reason="effective-git-policy",
            required_files=len(paths),
            eligible_files=len(paths) - len(ignored),
            ignored_files=len(ignored),
            ignored_samples=sorted(ignored)[:SAMPLE_LIMIT],
            ok=True,
        )
        index_before = None
        if staged:
            index_before, result["staged"] = _staged(
                repository, expected, markdown, absent
            )
            result["ok"] = (
                delivery == "git-eligible" and result["staged"]["status"] == "complete"
            )
        if ignored != _ignored(repository, paths) or (
            staged and index_before != _index(repository, staged=True)
        ):
            raise KnowledgeStorageError(
                "git",
                "Git policy or index changed during inspection",
                code="git-delivery-mutation",
            )
        session.recheck()
        _require_absent_authority(repository, absent)
        return result
    except (OSError, ValueError, UnicodeError, RuntimeError) as exc:
        result.update(
            delivery_state="indeterminate",
            reason=getattr(exc, "code", "git-delivery-indeterminate"),
            ok=False,
            error={"code": getattr(exc, "code", "git-delivery-indeterminate"), "message": str(exc)},
        )
        if staged:
            result["staged"] = {"status": "indeterminate"}
        return result


BRANCH_CHECK_SCHEMA = "llm-wiki-branch-wiki-check/v1"
_MAX_REF_BYTES = 1024


def current_branch(root: str | Path = ".") -> str | None:
    """Return the checked-out branch name, or ``None`` when HEAD is detached."""
    code, output = _command(
        _absolute_path(Path(root)), ["symbolic-ref", "--quiet", "--short", "HEAD"]
    )
    name = output.decode("utf-8", "replace").strip()
    return name if code == 0 and name else None


def ownership_write_refusal(root: str | Path = ".") -> str | None:
    """Explain why this checkout may not write generated wiki state.

    Returns ``None`` when the team policy lets the checked-out branch write.
    A policy that cannot be read is a refusal: it cannot show who may write.
    """
    from .team import TeamConfigError, load_team_config, team_config_path, wiki_ownership

    if not team_config_path(root).exists():
        return None
    try:
        ownership = wiki_ownership(load_team_config(root=root))
    except TeamConfigError as exc:
        return f"Team policy is invalid, so wiki ownership is unknown: {exc}"
    if not ownership.trunk_owned:
        return None
    try:
        branch = current_branch(root)
    except KnowledgeStorageError as exc:
        return f"Could not read the checked-out branch for trunk ownership: {exc}"
    if ownership.may_write(branch):
        return None
    allowed = ", ".join([ownership.trunk, *ownership.writer_branches])
    here = f"branch {branch!r}" if branch else "a detached HEAD"
    return (
        f"The generated wiki is trunk-owned and this checkout is on {here}. "
        f"Only {allowed} may write it. Preview with --dry-run and leave the "
        "wiki to the trunk refresh."
    )


def inspect_branch_wiki_changes(
    wiki_dir: str | Path,
    *,
    base: str,
    branch: str | None = None,
    root: str | Path = ".",
) -> dict[str, Any]:
    """Report generated wiki paths a branch changed since ``base``.

    Under trunk ownership a non-writer branch must leave generated paths as
    they are at its merge base. Only Git metadata is read: no snapshot is
    validated and no source is scanned.
    """
    from .team import TeamConfigError, load_team_config, wiki_ownership

    result: dict[str, Any] = {
        "schema_version": BRANCH_CHECK_SCHEMA,
        "base": base,
        "branch": branch,
        "checked": False,
        "reason": "not-inspected",
        "generated_changes": 0,
        "generated_samples": [],
        "authored_changes": 0,
        "read_only": True,
        "ok": False,
    }
    if (
        not isinstance(base, str)
        or not base
        or base.startswith("-")
        or "\0" in base
        or len(base.encode("utf-8")) > _MAX_REF_BYTES
    ):
        raise KnowledgeStorageError("base", "an explicit bounded Git reference is required")
    try:
        ownership = wiki_ownership(load_team_config(root=root))
    except TeamConfigError as exc:
        result["reason"] = "team-policy-invalid"
        result["error"] = {"code": "team-policy-invalid", "message": str(exc)}
        return result
    result["ownership"] = ownership.to_dict()
    if not ownership.trunk_owned:
        result.update(ok=True, reason="branch-ownership")
        return result
    wiki_root = _absolute_path(Path(wiki_dir))
    policy = classify_wiki_git_policy(wiki_root)
    if policy.repository_root is None or policy.wiki_path is None:
        result["reason"] = policy.reason
        return result
    repository = policy.repository_root
    evaluated = branch if branch is not None else current_branch(repository)
    result["branch"] = evaluated
    if ownership.may_write(evaluated):
        result.update(ok=True, reason="writer-branch")
        return result
    code, _ = _command(repository, ["rev-parse", "--verify", "--quiet", base + "^{commit}"])
    if code:
        result["reason"] = "base-unresolved"
        return result
    prefix = policy.wiki_path.rstrip("/")
    code, output = _command(
        repository,
        ["diff", "--name-only", "-z", "--no-renames", base + "...HEAD", "--", prefix],
    )
    if code or (output and not output.endswith(b"\0")):
        result["reason"] = "diff-unavailable"
        return result
    generated: list[str] = []
    authored = 0
    for raw in output[:-1].split(b"\0") if output else []:
        path = raw.decode("utf-8", "surrogateescape")
        relative = path[len(prefix) + 1:] if path.startswith(prefix + "/") else path
        if ownership.is_authored(relative):
            authored += 1
        else:
            generated.append(path)
    generated.sort()
    result.update(
        checked=True,
        ok=not generated,
        reason="generated-paths-unchanged" if not generated else "generated-paths-changed",
        generated_changes=len(generated),
        generated_samples=[
            path.encode("utf-8", "surrogateescape").decode("utf-8", "replace")
            for path in generated[:SAMPLE_LIMIT]
        ],
        authored_changes=authored,
    )
    return result

"""Private, cold source inventories for pinned Git endpoints.

The caller supplies the accepted revision and any trusted, previously prepared
helper handles. Nothing in either endpoint grants execution authority. Paths in
the returned inventories and trees are valid only inside the context manager.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import stat
import subprocess
import tempfile
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType

import llm_wiki_cli
import llm_wiki_engine
from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest
from llm_wiki_engine.host import HostCapabilityError, NoProcessHost, current_host, using_host
from llm_wiki_engine.progress import with_progress
from llm_wiki_engine.source_selection import SOURCE_SELECTION_PATH, SourceSelectionError
from llm_wiki_engine.validation import portable_path_key

from . import analysis_capture
from .change_selection import GitRangeSelection, _DEPRECATED_FSYNC_WARNING, _safe_diff_path
from .domain_pack import CODE_DOCS_PACK, using_pack
from .drift_admission import Admission, CaptureBudget, ExtractionPlan, PathOutcome, spec_outcomes
from .extraction_service import InventoryRequest, InventoryResult, get_inventory_result
from .extractor_registry import EXTRACTOR_REGISTRY
from .helper_cache import _executable_identity, validate_handle
from .helper_runtime import (
    PreparedHelperHandle,
    helper_operation,
    helper_policy,
    prepared_helper_operation,
)
from .source_snapshot import (
    SourceSnapshot,
    SourceSnapshotError,
    build_source_snapshot,
    source_snapshot_matches_current_files,
)
from .team import TEAM_CONFIG_PATH


class DriftSnapshotError(ValueError):
    """Missing, unsafe or unverifiable input. No comparison can be certified."""

    exit_code = 2


class DriftInputError(DriftSnapshotError):
    """A committed input that a person can correct.

    A public report can show the text. It contains no diagnostic of another
    program and no file content, only limits and names in the repository.
    """


@dataclass(frozen=True)
class DriftSource:
    snapshot: SourceSnapshot
    inventory: InventoryResult
    admission: Admission


@dataclass(frozen=True)
class DriftEndpoint:
    sha: str
    root: Path  # Complete repository, including out-of-scope files and wiki.
    source_present: bool
    accepted: DriftSource  # Endpoint sources under accepted selection controls.
    proposed: DriftSource  # Same sources under this endpoint's own controls.
    changed_controls: tuple[str, ...]
    specs: Mapping[str, PathOutcome]
    profile: str
    helpers: Mapping[str, str]
    links: Mapping[str, str] = field(default_factory=dict)  # Repository path to blob ID.
    submodules: Mapping[str, str] = field(default_factory=dict)  # Repository path to commit ID.


@dataclass(frozen=True)
class DriftSnapshots:
    base: DriftEndpoint
    head: DriftEndpoint
    policy_sha: str
    policy: Mapping[str, bytes]
    policy_digest: str
    provider: str
    helpers: Mapping[str, str]
    changed_paths: frozenset[str] = frozenset()  # Repository relative, including the wiki.
    new_executables: frozenset[str] = frozenset()
    head_paths: frozenset[str] = frozenset()  # Exact Git spelling, independent of host aliases.
    # Only PR ownership requires topology. Explicit two-dot ranges need no
    # common ancestor and must still work when history is unavailable.
    pr_merge_base: Callable[[], str | None] | None = field(default=None, repr=False, compare=False)
    changed_modes: frozenset[str] = frozenset()
    # File permissions on a private materialization do not represent Git modes.
    base_blob_ids: Mapping[str, str] = field(default_factory=dict, repr=False)
    base_executables: frozenset[str] | None = None
    # A merge group names its own base. Only the objects can show that the base
    # was built on the accepted target and the head on that base.
    queued_on_target: Callable[[], bool] | None = field(default=None, repr=False, compare=False)


# Cold materialization admission, per commit. Never truncate the inventory.
_MAX_ENTRIES = 100_000
_MAX_BYTES = 1 << 30
_MAX_OBJECT_BYTES = 128 << 20
_BATCH_BYTES = 8 << 20
_OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
_TEAM = TEAM_CONFIG_PATH.as_posix()
_REGULAR = (b"100644", b"100755")
_LINK, _SUBMODULE = "120000", "160000"
# The generator ignores a link that leads nowhere or out of the repository.
# Such a link keeps its place, so that a selection rule still sees it.
_DEAD_LINK = ".llm-wiki-link-out-of-repository"
_MAX_LINK_HOPS = 40
_MAX_LINK_BYTES = 4095


def _environment(work: Path) -> dict[str, str]:
    home, temp = work / "home", work / "tmp"
    home.mkdir()
    temp.mkdir()
    env = {
        "HOME": str(home), "USERPROFILE": str(home), "XDG_CACHE_HOME": str(home / "cache"),
        "TMPDIR": str(temp), "TEMP": str(temp), "TMP": str(temp), "LC_ALL": "C",
    }
    if os.name == "nt":
        env["SYSTEMROOT"] = current_host().environ["SYSTEMROOT"]
    return env


class _Objects:
    """Read raw typed objects, verifying the hash chain from commit to bytes."""

    def __init__(self, repository: Path, work: Path, env: dict[str, str], sha: str, host, budget):
        self.host = host
        self.budget = budget
        git = shutil.which("git", path=self.host.environ.get("PATH", os.defpath))
        if not git or Path(git).resolve().is_relative_to(repository):
            raise DriftSnapshotError("Git must be available outside the target repository")
        self.git = str(Path(git).resolve())
        self.env = dict(
            env, GIT_ALLOW_PROTOCOL="", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
            GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
        )
        self.directory = work / "objects-reader"
        self.directory.mkdir()
        # Resolve linked worktrees and bare repositories once. Object reads use
        # only this database, with no repository refs, hooks or promisor remotes.
        metadata = repository / ".git"
        git_dir = metadata if metadata.exists() else repository
        lines = self._git(
            f"--git-dir={git_dir}", "rev-parse", "--show-object-format", "--is-shallow-repository",
            "--path-format=absolute", "--git-path", "objects",
        ).splitlines()
        self.algorithm = "sha1" if len(sha) == 40 else "sha256"
        if len(lines) != 3 or lines[0] != self.algorithm.encode():
            raise DriftSnapshotError("Unavailable or incompatible Git object database")
        self.shallow = lines[1] != b"false"
        objects = Path(os.fsdecode(lines[2]))
        if not objects.is_absolute() or not objects.is_dir():
            raise DriftSnapshotError("Missing Git object database")
        self.env.update(GIT_DIR=str(self.directory), GIT_OBJECT_DIRECTORY=str(objects))
        (self.directory / "refs").mkdir()
        (self.directory / "HEAD").write_text("ref: refs/heads/unused\n", encoding="ascii")
        if self.algorithm == "sha256":
            (self.directory / "config").write_text(
                "[core]\nrepositoryformatversion = 1\n[extensions]\nobjectformat = sha256\n",
                encoding="ascii",
            )

    def _git(self, *args: str, data: bytes = b"") -> bytes:
        result = self.host.run(
            [self.git, "--no-pager", "--no-replace-objects", "-c", "core.fsmonitor=false",
             "-c", f"core.hooksPath={os.devnull}", *args],
            cwd=self.directory, env=self.env.copy(), input=data, capture_output=True,
            check=True, timeout=min(30, self.budget.remaining()),
        )
        if set(result.stderr.splitlines()) - {_DEPRECATED_FSYNC_WARNING}:
            raise DriftSnapshotError("Git reported a diagnostic while reading snapshot inputs")
        return result.stdout

    def _batch(self, option: str, ids: list[str]) -> bytes:
        data = ("\n".join(ids) + "\n").encode("ascii")
        return self._git("cat-file", option, data=data)

    def unique_merge_base(self, target: str, head: str) -> str | None:
        """Check pinned IDs in the private Git directory without refs or grafts."""
        if self.shallow:
            return None
        try:
            # The shared object database may also contain an untrusted
            # commit graph. Read parents directly from the Git objects.
            bases = self._git(
                "-c", "core.commitGraph=false", "merge-base", "--all", target, head,
            ).decode("ascii").splitlines()
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
        return bases[0] if len(bases) == 1 and _OID.fullmatch(bases[0]) else None

    def queued(self, target: str, base: str, head: str) -> bool:
        """Whether a merge queue could build base on the target and head on base."""
        return (base != head and self.unique_merge_base(target, base) == target
                and self.unique_merge_base(base, head) == base)

    def read(self, kind: str, ids: list[str]) -> Iterator[bytes]:
        if not ids:
            return
        headers = self._batch("--batch-check", ids).splitlines()
        if len(headers) != len(ids):
            raise DriftSnapshotError("Incomplete Git object list")
        sizes = []
        for oid, header in zip(ids, headers):
            prefix = f"{oid} {kind} ".encode("ascii")
            size = header.removeprefix(prefix)
            if not header.startswith(prefix) or not size.isdigit():
                raise DriftSnapshotError(f"Missing or invalid Git {kind}")
            sizes.append(int(size))
        self.remaining -= sum(sizes)
        if max(sizes) > _MAX_OBJECT_BYTES:
            raise DriftInputError(
                f"Git {kind} exceeds single object byte budget of {_MAX_OBJECT_BYTES} bytes. "
                "Reduce the oversized object before repeating capture"
            )
        if self.remaining < 0:
            raise DriftInputError(
                f"Snapshot exceeds Git object byte budget of {_MAX_BYTES} bytes. "
                "Review full-tree capacity before repeating capture"
            )
        start = 0
        while start < len(ids):
            end, total = start + 1, sizes[start]
            while end < len(ids) and total + sizes[end] <= _BATCH_BYTES:
                total += sizes[end]
                end += 1
            raw = self._batch("--batch", ids[start:end])
            position = 0
            for index in range(start, end):
                header = headers[index] + b"\n"
                if not raw.startswith(header, position):
                    raise DriftSnapshotError("Git object header changed")
                position += len(header)
                content = raw[position:position + sizes[index]]
                position += sizes[index]
                digest = hashlib.new(self.algorithm, f"{kind} {len(content)}\0".encode())
                digest.update(content)
                if digest.hexdigest() != ids[index] or raw[position:position + 1] != b"\n":
                    raise DriftSnapshotError("Git object failed identity verification")
                position += 1
                yield content
            if position != len(raw):
                raise DriftSnapshotError("Unexpected trailing Git object data")
            start = end

    def tree(
        self, sha: str, *, executable: set[str] | None = None,
        special: dict[str, tuple[str, str]] | None = None,
    ) -> dict[str, str]:
        """Return regular files. Refuse links and submodules unless special collects them."""
        self.remaining = _MAX_BYTES
        commit, = self.read("commit", [sha])
        tree = commit.partition(b"\n")[0].removeprefix(b"tree ").decode("ascii")
        if not commit.startswith(b"tree ") or not _OID.fullmatch(tree) or len(tree) != len(sha):
            raise DriftSnapshotError("Invalid Git commit tree")
        files = {}
        pending = {"": tree}
        count = 0
        while pending:
            level, pending = pending, {}
            for prefix, raw in zip(level, self.read("tree", list(level.values())), strict=True):
                offset = 0
                seen = set()
                while offset < len(raw):
                    count += 1
                    if count > _MAX_ENTRIES:
                        raise DriftInputError(
                            f"Snapshot exceeds Git tree entry budget of {_MAX_ENTRIES} entries. "
                            "Review full-tree capacity before repeating capture"
                        )
                    separator = raw.index(b"\0", offset)
                    mode, _, name = raw[offset:separator].partition(b" ")
                    offset = separator + 1 + len(sha) // 2
                    oid = raw[separator + 1:offset].hex()
                    component = name.decode("utf-8")
                    path = _safe_diff_path(prefix + component)
                    key = portable_path_key(path)
                    if b"/" in name or key in seen or offset > len(raw):
                        raise DriftInputError("Unsafe or colliding Git tree entry")
                    if portable_path_key(component) == ".gitignore" and component != ".gitignore":
                        raise DriftInputError("Ambiguous ignore control spelling")
                    if key == _TEAM and (path != _TEAM or mode not in _REGULAR):
                        raise DriftInputError("Ambiguous team control path")
                    seen.add(key)
                    if mode == b"40000":
                        pending[path + "/"] = oid
                    elif mode in _REGULAR:
                        files[path] = oid
                        if executable is not None and mode == b"100755":
                            executable.add(path)
                    elif special is not None and mode.decode("ascii") in (_LINK, _SUBMODULE):
                        special[path] = (mode.decode("ascii"), oid)
                    else:
                        raise DriftInputError("Snapshot contains a link, submodule or unknown mode")
        return files


def _write(root: Path, path: str, data: bytes) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(data)
    target.chmod(0o400)


def _stays_inside(path: str, texts: Mapping[str, str], spelled: Mapping[str, str]) -> bool:
    """Follow one link by name alone, through every other link on its way."""
    pending, walked, hops = path.split("/")[::-1], [], 0
    while pending:
        part = pending.pop()
        if part in ("", "."):
            continue
        if part == "..":
            if not walked:
                return False
            walked.pop()
            continue
        walked.append(part)
        current = "/".join(walked)
        # A file system that ignores case could turn off at another entry.
        if spelled.get(portable_path_key(current), current) != current:
            return False
        if current in texts:
            hops += 1
            if hops > _MAX_LINK_HOPS or not texts[current] or texts[current].startswith("/"):
                return False
            walked.pop()
            pending.extend(reversed(texts[current].split("/")))
    return True


def _private_links(
    objects: _Objects, files: Mapping[str, str], special: Mapping[str, tuple[str, str]],
) -> dict[str, str]:
    """Reproduce links within the tree. All others must not reach the machine outside it."""
    paths = [path for path, (mode, _) in special.items() if mode == _LINK]
    if not paths:
        return {}
    if os.name != "posix":
        raise DriftInputError("Links in a snapshot need a POSIX file system")
    texts = {}
    for path, raw in zip(paths, objects.read("blob", [special[path][1] for path in paths]), strict=True):
        try:
            texts[path] = "" if len(raw) > _MAX_LINK_BYTES or b"\0" in raw else raw.decode("utf-8")
        except UnicodeDecodeError:
            texts[path] = ""
    spelled: dict[str, str] = {}
    for path in (*files, *special):
        while path and portable_path_key(path) not in spelled:
            spelled[portable_path_key(path)] = path
            path = path.rpartition("/")[0]
    dead = _DEAD_LINK
    while any(key.rpartition("/")[2] == portable_path_key(dead) for key in spelled):
        dead += "-"  # A repository can contain any name.
    return {path: text if _stays_inside(path, texts, spelled) else dead for path, text in texts.items()}


def _write_links(root: Path, links: Mapping[str, str]) -> None:
    for path, text in links.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(text, target)
    # The file system decides which names are equal, so it has the last word.
    if any(not Path(os.path.realpath(root / path)).is_relative_to(root) for path in links):
        raise DriftSnapshotError("A link leads out of its private tree")


def _verify_tree(root: Path, files: Mapping[str, str], links: Mapping[str, str] = MappingProxyType({})) -> None:
    """Check all files and links, including wiki, manifests and ignored paths."""
    seen = set()
    pending = [root]
    while pending:
        directory = pending.pop()
        if not stat.S_ISDIR(directory.lstat().st_mode):
            raise DriftSnapshotError("Materialized tree directory changed")
        with os.scandir(directory) as entries:
            for entry in entries:
                path = Path(entry.path)
                if entry.is_dir(follow_symlinks=False):
                    pending.append(path)
                    continue
                relative = path.relative_to(root).as_posix()
                if relative in links and entry.is_symlink() and os.readlink(path) == links[relative]:
                    seen.add(relative)
                    continue
                oid = files.get(relative)
                if oid is None or not entry.is_file(follow_symlinks=False):
                    raise DriftSnapshotError("Unexpected materialized entry")
                metadata = entry.stat(follow_symlinks=False)
                algorithm = "sha1" if len(oid) == 40 else "sha256"
                digest = hashlib.new(algorithm, f"blob {metadata.st_size}\0".encode())
                with path.open("rb") as stream:
                    hashlib.file_digest(stream, lambda: digest)
                if digest.hexdigest() != oid:
                    raise DriftSnapshotError("Materialized blob changed")
                seen.add(relative)
    if seen != files.keys() | links.keys():
        raise DriftSnapshotError("Incomplete materialized tree")


@dataclass(frozen=True)
class _Tree:
    files: dict[str, str]
    links: dict[str, str] = field(default_factory=dict)  # Path to the text in the private copy.
    special: dict[str, tuple[str, str]] = field(default_factory=dict)  # Path to Git mode and ID.

    @property
    def entries(self) -> dict[str, str]:
        """Every entry with an identity that also changes with its type."""
        return {**self.files, **{path: f"{mode} {oid}" for path, (mode, oid) in self.special.items()}}

    def of_mode(self, selected: str) -> Mapping[str, str]:
        return MappingProxyType({path: oid for path, (mode, oid) in self.special.items() if mode == selected})


@dataclass(frozen=True)
class _Trees:
    sha: str
    root: Path
    source_present: bool
    accepted: SourceSnapshot
    proposed: SourceSnapshot
    changed_controls: tuple[str, ...]


def _control(path: str, prefix: str, selection_path: str) -> bool:
    return path.startswith(prefix) and (
        path == prefix + selection_path or path.rsplit("/", 1)[-1] == ".gitignore"
    )


def _parents(path: str) -> Iterator[str]:
    while path := path.rpartition("/")[0]:
        yield path


def _linked_ignores(
    special: Mapping[str, tuple[str, str]], prefix: str, selection_path: str, required: Iterable[str],
) -> dict[str, tuple[str, str]]:
    """Refuse a link or submodule on the way to a control, and return linked ignore files.

    The generator refuses a linked ignore file only where it reads one.
    """
    keys = [portable_path_key(path) + "/" for path in required]
    if any(key.startswith(portable_path_key(path) + "/") for path in special for key in keys):
        raise DriftInputError("A link or submodule takes the place of an accepted control")
    return {path: entry for path, entry in special.items() if _control(path, prefix, selection_path)}


def _accepted_tree(
    root, files, controls, policy, policy_ids, links: Mapping[str, str] = MappingProxyType({}),
) -> tuple[Path, dict[str, str]]:
    # A selected source can resolve imports elsewhere in the same commit.
    # Substitute only controls and admit the complete combined tree separately.
    overlay = root.with_name(root.name + "-accepted")
    overlay.mkdir()
    effective = {path: oid for path, oid in files.items() if path not in controls}
    effective.update({path: policy_ids[path] for path in controls.intersection(policy)})
    entries = {}
    remaining = _MAX_BYTES
    for path in (*effective, *links):
        entry = path
        while entry:
            key = portable_path_key(entry)
            if key in entries:
                if entries[key] != entry:
                    raise DriftInputError("Colliding accepted tree entry")
                break
            entries[key] = entry
            if len(entries) > _MAX_ENTRIES:
                raise DriftInputError(
                    f"Accepted tree exceeds entry budget of {_MAX_ENTRIES} entries. "
                    "Review the combined source and control tree"
                )
            entry = entry.rpartition("/")[0]
        if path in links:
            continue
        data = policy[path] if path in controls else (root / path).read_bytes()
        remaining -= len(data)
        if remaining < 0:
            raise DriftInputError(
                f"Accepted tree exceeds byte budget of {_MAX_BYTES} bytes. "
                "Review the combined source and control tree"
            )
        _write(overlay, path, data)
    _write_links(overlay, links)
    _verify_tree(overlay, effective, links)
    return overlay, effective


def _endpoint(
    objects: _Objects, sha: str, root: Path, source_root: str, source_selection: str | None,
    policy: Mapping[str, bytes], policy_ids: Mapping[str, str],
    trees: dict[Path, _Tree], include_tests: tuple[str, ...], executable: set[str],
    linked_ignores: Mapping[str, tuple[str, str]] | None,
) -> _Trees:
    special: dict[str, tuple[str, str]] = {}
    files = objects.tree(sha, executable=executable, special=None if linked_ignores is None else special)
    prefix = "" if source_root == "." else source_root + "/"
    selection = source_selection or SOURCE_SELECTION_PATH
    if _linked_ignores(special, prefix, selection, (_TEAM, prefix + selection)) != (linked_ignores or {}):
        raise DriftInputError("A link takes the place of an ignore file on one side only")
    # An accepted ignore file means nothing where this commit has no directory.
    taken = {portable_path_key(path) for path in (*files, *special)}
    policy = {path: data for path, data in policy.items() if path.rpartition("/")[2] != ".gitignore"
              or taken.isdisjoint(portable_path_key(parent) for parent in _parents(path))}
    controls = {path for path in files.keys() | policy.keys() if _control(path, prefix, selection)}
    changed = tuple(sorted(
        path for path in controls | policy.keys() if files.get(path) != policy_ids.get(path)
    ))
    root.mkdir()
    for path, data in zip(files, objects.read("blob", list(files.values())), strict=True):
        _write(root, path, data)
    links = _private_links(objects, files, special)
    _write_links(root, links)
    for path, (mode, _) in special.items():
        if mode == _SUBMODULE:  # Git creates an empty directory for each one.
            (root / path).mkdir(parents=True, exist_ok=True)
    trees[root] = _Tree(files, links, special)
    _verify_tree(root, files, links)
    source = root / source_root
    present = any(path.startswith(prefix) for path in files) or source_root == "."
    if present != source.is_dir() or source.is_file():
        raise DriftSnapshotError("Source root is not an exact Git directory")
    if not present:
        # The complete verified tree proves a whole-root addition or deletion.
        # Applying an accepted control here would fabricate a source directory.
        empty = build_source_snapshot(source, include_tests=include_tests)
        return _Trees(sha, root, False, empty, empty, changed)

    def snapshot(directory: Path) -> SourceSnapshot:
        captured = build_source_snapshot(
            directory / source_root, source_selection=source_selection, include_tests=include_tests,
            coherent=True, max_files=_MAX_ENTRIES, max_bytes=_MAX_BYTES,
        )
        required = set(captured.all_source_paths) | captured.captured_gitignore_paths
        for inputs in (captured.package_markers, captured.compose_candidates,
                       captured.dockerfile_candidates, captured.yaml_candidates):
            required.update(item.rel_path for item in inputs)
        if not required.issubset(captured.captured_content_hashes):
            raise DriftSnapshotError("Missing selected source or control commitment")
        return captured

    proposed = snapshot(root)
    accepted = proposed
    if controls.intersection(changed):
        overlay, effective = _accepted_tree(root, files, controls, policy, policy_ids, links)
        trees[overlay] = _Tree(effective, links)
        accepted = snapshot(overlay)
    return _Trees(sha, root, present, accepted, proposed, changed)


class _PrivateHost(NoProcessHost):
    def __init__(self, work: Path, env: dict[str, str]):
        super().__init__()
        self.work = work
        self.environment = MappingProxyType(env)

    @property
    def environ(self) -> Mapping[str, str]:
        return self.environment

    def cwd(self) -> Path:
        return self.work


def _runtime_stamp(path: Path) -> tuple:
    resolved = path.resolve(strict=True)
    info = resolved.stat()
    return (resolved, info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


@dataclass(frozen=True)
class _NodeRuntime:
    executable: Path
    stamp: tuple
    digest: str

    @classmethod
    def capture(cls, executable: Path) -> _NodeRuntime:
        stamp = _runtime_stamp(executable)
        identity = _executable_identity({"node": str(executable)})["node"]
        if stamp != _runtime_stamp(executable) or identity["path"] != str(stamp[0]):
            raise DriftSnapshotError("Node executable changed during capture")
        return cls(executable, stamp, "sha256:" + identity["sha256"])


class _ExtractorHost(_PrivateHost):
    """Grant only the prepared extractors for the current source root."""

    def __init__(self, work, env, host, handles, source, tree, node_runtime, plan):
        super().__init__(work, env)
        self.host = host
        self.source = str(source)
        self.tree = tree
        self.handles = handles
        self.node_runtime = node_runtime
        self.plan = plan

    def run(self, args, **options):
        for handle in self.handles:
            if handle.language == "typescript":
                node = handle.runtime_executables["node"]
                if self.node_runtime is None or self.node_runtime.stamp != _runtime_stamp(Path(node)):
                    raise DriftSnapshotError("Node executable changed before extraction")
                prefix = [node, str(handle.root / "extract.js")]
                probe = args == [node, "--version"]
            else:
                prefix = [str(handle.path)]
                probe = False
            prefix += ["--src-dir", self.source]
            if probe or args[:len(prefix)] == prefix:
                if options.get("shell") or options.get("executable") or not validate_handle(handle):
                    break
                if handle.language == "typescript" and not probe:
                    # Restrict compiler dependency resolution to this verified
                    # commit view and this prepared helper, including its libraries.
                    roots = (self.tree, handle.root)
                    if any("*" in str(path) for path in roots):
                        raise DriftSnapshotError("Wildcard in Node read permission root")
                    args = [args[0], "--permission", *(f"--allow-fs-read={path}" for path in roots),
                            *args[1:]]
                options.update(cwd=self.work, env=dict(self.environ))
                if probe:
                    options["timeout"] = min(options["timeout"], self.plan.budget.remaining())
                    return self.host.run(args, **options)
                return self.plan.run(self.host, handle.language, args, options)
        raise HostCapabilityError("Only pinned drift helpers may run")


def _validate_providers(repository: Path) -> None:
    cli = Path(llm_wiki_cli.__file__).resolve(strict=True).parent
    engine = Path(llm_wiki_engine.__file__).resolve(strict=True).parent
    if any(root.is_relative_to(repository) or repository.is_relative_to(root) for root in (cli, engine)):
        raise DriftSnapshotError("Analysis providers must be outside the target repository")
    # Capture can prefer an installed sibling engine. Its bytes must describe
    # the runtime actually serving this comparison, including split installs.
    if (cli != Path(__file__).resolve().parents[1]
            or cli != Path(analysis_capture.__file__).resolve().parents[1]
            or engine != analysis_capture.engine_package_root(cli).resolve(strict=True)):
        raise DriftSnapshotError("Loaded providers differ from the analysis capture roots")
    if analysis_capture.registry()["executors"] != EXTRACTOR_REGISTRY:
        raise DriftSnapshotError("Unexpected built-in extractor registry")


def _validate_helper(handle: PreparedHelperHandle, repository: Path) -> None:
    if (any(path.resolve().is_relative_to(repository)
            for path in (handle.cache_root, handle.root, handle.path))
            or repository.is_relative_to(handle.root.resolve())
            or str(handle.path) != handle.receipt.get("path") or not validate_handle(handle)):
        raise DriftSnapshotError("Expected a verified prepared helper outside the repository")
    if handle.language == "typescript":
        node = Path(handle.runtime_executables.get("node", ""))
        if not node.is_absolute() or node.resolve(strict=True).is_relative_to(repository):
            raise DriftSnapshotError("Expected an independent prepared Node runtime")


def _inventory(snapshot: SourceSnapshot, tree: Path, helpers, host, work, env, components,
               node_runtime, budget: CaptureBudget, *, implementation: bool = False) -> DriftSource:
    budget.remaining()
    plan = ExtractionPlan(snapshot, helpers, budget)
    languages = plan.languages
    operation_handles = [helpers[key] for key in plan.chunks if key in languages]
    extractor = _ExtractorHost(work, env, host, operation_handles, snapshot.root, tree,
                               node_runtime, plan)
    with (
        prepared_helper_operation(snapshot.root, operation_handles),
        using_host(extractor),
    ):
        captured = analysis_capture.capture_analysis(
            EXTRACTOR_REGISTRY, source_root=snapshot.root, languages=languages,
        )
        expected = {"agent-wiki-cli", "llm-wiki/extractor/infrastructure"}
        expected.update("llm-wiki/extractor/" + language for language in languages)
        if not expected.issubset(captured):
            raise DriftSnapshotError("Missing trusted analysis provider")
        for key, identity in captured.items():
            if components.setdefault(key, identity) != identity:
                raise DriftSnapshotError("Analysis provider changed between snapshots")
        budget.remaining()
        result = get_inventory_result(InventoryRequest(
            src_dir=snapshot.root, source_snapshot=snapshot, include_tests=snapshot.include_tests,
            only_files=([p for key in sorted(languages) for p in snapshot.language_paths(key)]
                        if plan.blocked else None),
            include_plugins=False, cache_options=None,
            deep=True, include_empty=True, capture_path_outcomes=True,
            capture_data_effect_observations=True, capture_import_observations=True,
            capture_implementation_observations=implementation,
        ))
    if not plan.timeouts:
        budget.remaining()
    if (result.plugin_components or result.producer_plugin_components
            or result.extractor_registry != EXTRACTOR_REGISTRY or result.cache_stats is not None
            or result.source_snapshot is not snapshot or not result.analysis_components
            or any(captured.get(key) != value for key, value in result.analysis_components.items())
            or not (result.path_outcomes.keys() | result.inventory.keys())
            <= set(snapshot.all_source_paths)):
        raise DriftSnapshotError("Incomplete or inconsistent source extraction")
    result, admission = plan.reconcile(result)
    return DriftSource(snapshot, result, admission)


def _verified_helpers(repository: Path, trusted_helpers):
    helpers = {}
    for handle in trusted_helpers:
        _validate_helper(handle, repository)
        if handle.language in helpers:
            raise DriftSnapshotError("Duplicate prepared helper")
        helpers[handle.language] = handle
    return helpers


def _capture(
    repository: Path, selection: GitRangeSelection, policy_sha: str, policy_paths: tuple[str, ...],
    source_selection: str | None, include_tests: tuple[str, ...], trusted_helpers, work, env, host, trees,
    required_specs: tuple[str, ...], allow_partial: bool, budget: CaptureBudget,
    implementation: bool = False,
    required_specs_from_base: Callable[[Path, Mapping[str, bytes]], tuple[str, ...]] | None = None,
    observe_team_policy: Callable[[bytes | None], None] | None = None,
    allow_links: bool = False,
) -> tuple[DriftSnapshots, _NodeRuntime | None]:
    _validate_providers(repository)
    helpers = _verified_helpers(repository, trusted_helpers) if observe_team_policy is None else {}
    source_root = selection.source_root
    prefix = "" if source_root == "." else _safe_diff_path(source_root) + "/"
    selection_path = SOURCE_SELECTION_PATH if source_selection is None else _safe_diff_path(source_selection)
    required = {_safe_diff_path(path) for path in policy_paths}
    if source_selection is not None:
        required.add(prefix + selection_path)
    for sha in (selection.base_sha, selection.head_sha, policy_sha):
        if (not isinstance(sha, str) or not _OID.fullmatch(sha)
                or len(sha) != len(selection.base_sha) or not sha.strip("0")):
            raise DriftSnapshotError("Expected full, compatible Git commit identities")
    specs = tuple(sorted({_safe_diff_path(path) for path in required_specs}))
    objects = _Objects(repository, work, env, policy_sha, host, budget)
    special: dict[str, tuple[str, str]] = {}
    policy_ids = {
        path: oid for path, oid in objects.tree(policy_sha, special=special if allow_links else None).items()
        if path == _TEAM or path in required or _control(path, prefix, selection_path)
    }
    linked_ignores = _linked_ignores(
        special, prefix, selection_path, required | {_TEAM, prefix + selection_path},
    ) if allow_links else None
    # A range preview can retain a proven refusal even if a different input
    # fails. Observe only the team blob (or its verified absence) here, before
    # checking other controls, helpers or either endpoint's source selection.
    policy: dict[str, bytes] = {}
    if observe_team_policy is not None:
        if _TEAM in policy_ids:
            policy[_TEAM], = objects.read("blob", [policy_ids[_TEAM]])
        observe_team_policy(policy.get(_TEAM))
        helpers = _verified_helpers(repository, trusted_helpers)
    if not required.issubset(policy_ids):
        raise DriftInputError(
            f"Missing required accepted policy input {min(required - policy_ids.keys())!r}. "
            "Restore the accepted policy or review its configured path"
        )
    remaining = [path for path in policy_ids if path not in policy]
    content = objects.read("blob", [policy_ids[path] for path in remaining])
    policy.update(zip(remaining, content, strict=True))
    digest = sha256_digest(compact_bytes({path: sha256_digest(data) for path, data in policy.items()}))
    components = {}
    # An optional team policy is an ownership input. Its edits get independent
    # review and cannot influence source selection. Explicit controls stay required.
    controls = {p: data for p, data in policy.items() if p != _TEAM or p in required}
    executable: dict[str, set[str]] = {"base": set(), "head": set()}
    endpoints = [
        _endpoint(objects, sha, work / role, source_root, source_selection, controls, policy_ids,
                  trees, include_tests, executable[role], linked_ignores)
        for role, sha in (("base", selection.base_sha), ("head", selection.head_sha))
    ]
    if not any(endpoint.source_present for endpoint in endpoints):
        raise DriftInputError("Source root is absent from both Git commits")
    if required_specs_from_base is not None:
        # A writer's export selector can be persisted in the landed wiki.
        # Resolve it once, before admission or profile construction, exclusively
        # from verified base bytes. Admit the same path on both endpoints.
        selected = required_specs_from_base(endpoints[0].root, MappingProxyType(policy))
        specs = tuple(sorted(set(specs) | {_safe_diff_path(path) for path in selected}))
    node_runtime = None
    if "typescript" in helpers and any(
        view.files_by_language.get("typescript")
        for endpoint in endpoints for view in (endpoint.accepted, endpoint.proposed)
    ):
        node_runtime = _NodeRuntime.capture(Path(helpers["typescript"].runtime_executables["node"]))

    def analyze(endpoint: _Trees) -> tuple[DriftSource, DriftSource, Mapping[str, PathOutcome]]:
        def require_complete(outcomes):
            if not allow_partial:
                for path, item in outcomes.items():
                    if item.supported and not item.complete:
                        raise DriftSnapshotError(
                            f"{endpoint.sha} {path!r}: {item.reason}. {item.recovery}"
                        )

        def collect(snapshot: SourceSnapshot) -> DriftSource:
            tree = next((root for root in trees if root / source_root == snapshot.root), None)
            if tree is None:
                raise DriftSnapshotError("Unbound source tree")
            source = _inventory(snapshot, tree, helpers, host, work, env, components,
                                node_runtime, budget, implementation=implementation)
            require_complete(source.admission.paths)
            return source

        inputs = spec_outcomes(endpoint.root, trees[endpoint.root].files, specs)
        require_complete(inputs)
        accepted = collect(endpoint.accepted)
        proposed = accepted if endpoint.accepted is endpoint.proposed else collect(endpoint.proposed)
        return accepted, proposed, inputs

    # Finish both captures first. A provider needed by just one endpoint
    # must still participate in the common comparison profile.
    captures = [analyze(endpoint) for endpoint in endpoints]
    provider_inputs = {
        key: [value["implementation"], value["runtime"]] for key, value in components.items()
    }
    if node_runtime is not None:
        provider_inputs["runtime/node"] = [node_runtime.digest]
    provider = sha256_digest(compact_bytes(provider_inputs))
    fingerprints = {
        language: handle.receipt["artifact_fingerprint"] for language, handle in helpers.items()
        if "llm-wiki/extractor/" + language in components
    }
    frozen_helpers = MappingProxyType(fingerprints)
    profile = sha256_digest(compact_bytes({
        "schema": "drift-capture/v1", "policy": [policy_sha, digest], "provider": provider,
        "helpers": fingerprints, "source_root": source_root, "source_selection": source_selection,
        "include_tests": sorted(include_tests), "specs": specs,
        **({"implementation": True} if implementation else {}),
    }))
    base, head = (
        DriftEndpoint(endpoint.sha, endpoint.root, endpoint.source_present, accepted, proposed,
                      endpoint.changed_controls, inputs, profile, frozen_helpers,
                      links=trees[endpoint.root].of_mode(_LINK), submodules=trees[endpoint.root].of_mode(_SUBMODULE))
        for endpoint, (accepted, proposed, inputs) in zip(endpoints, captures, strict=True)
    )
    before, after = trees[base.root].entries, trees[head.root].entries
    changed = frozenset(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))
    changed_modes = frozenset(executable["base"] ^ executable["head"])
    changed |= changed_modes
    snapshots = DriftSnapshots(
        base, head, policy_sha, MappingProxyType(policy), digest, provider,
        frozen_helpers, changed, frozenset(executable["head"] - executable["base"]),
        frozenset(trees[head.root].files), lambda: objects.unique_merge_base(policy_sha, head.sha), changed_modes,
        MappingProxyType(trees[base.root].files), frozenset(executable["base"]),
        queued_on_target=lambda: objects.queued(policy_sha, base.sha, head.sha),
    )
    return snapshots, node_runtime


@contextmanager
def _checked_inputs():
    try:
        yield
    except DriftSnapshotError:
        raise
    except (SourceSelectionError, SourceSnapshotError) as exc:
        # An error of the operating system can name the private tree.
        refused = DriftSnapshotError if isinstance(exc.__cause__, OSError) else DriftInputError
        raise refused(
            f"{exc.field}: {exc.message}. Correct the source selection or review a narrower scope"
        ) from exc
    except TimeoutError as exc:
        raise DriftSnapshotError(f"{exc}. Repeat within an approved job budget") from exc
    except subprocess.TimeoutExpired as exc:
        raise DriftSnapshotError(
            "Git snapshot read timed out. Check the 30s command limit and approved job budget"
        ) from exc
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, MemoryError,
            subprocess.SubprocessError) as exc:
        raise DriftSnapshotError("Cannot verify all drift snapshot inputs") from exc


def read_commit_entries(repository: Path, sha: str) -> tuple[Mapping[str, str], frozenset[str]]:
    """Read verified blob IDs and executable paths without consulting a checkout."""
    if type(sha) is not str or not _OID.fullmatch(sha) or not sha.strip("0"):
        raise DriftSnapshotError("Expected a complete verified Git commit identity")
    with _checked_inputs():
        repo = Path(repository).resolve(strict=True)
        parent = (Path("/tmp") if os.name == "posix" else Path(tempfile.gettempdir())).resolve(strict=True)
        if parent.is_relative_to(repo):
            raise DriftSnapshotError("Private scratch must be outside the repository")
        with tempfile.TemporaryDirectory(prefix="wiki-tree-", dir=parent) as directory:
            work = Path(directory)
            objects = _Objects(repo, work, _environment(work), sha, current_host(), CaptureBudget(None))
            executable: set[str] = set()
            return MappingProxyType(objects.tree(sha, executable=executable)), frozenset(executable)


@contextmanager
def open_drift_snapshots(
    repository: str | Path,
    selection: GitRangeSelection,
    *,
    policy_sha: str,
    policy_paths: tuple[str, ...] = (),
    source_selection: str | None = None,
    include_tests: tuple[str, ...] = (),
    trusted_helpers: tuple[PreparedHelperHandle, ...] = (),
    scratch_parent: Path | None = None,
    required_specs: tuple[str, ...] = (),
    required_specs_from_base: Callable[[Path, Mapping[str, bytes]], tuple[str, ...]] | None = None,
    observe_team_policy: Callable[[bytes | None], None] | None = None,
    allow_partial: bool = False,
    allow_links: bool = False,
    capture_implementation: bool = False,
    timeout_seconds: float | None = None,
) -> Iterator[DriftSnapshots]:
    """Bind both complete endpoint trees and an independently accepted policy.

    Explicit policy paths are required, repository-relative opaque inputs.
    The team policy is always captured if present, even outside source_root.
    Selection paths are relative to the selected source root. The accepted
    controls always come from policy_sha, even for an endpoint that edits them.
    Required specs are repository-relative paths checked on both endpoints.
    A trusted selector can add paths from the verified base root before
    admission. The optional policy observer receives only the accepted team
    blob or its verified absence. Neither may read the caller's checkout.
    With allow_partial, consult each source's admission and the endpoint's specs
    before interpreting missing records. The timeout covers both captures.
    With allow_links, the trees contain links as a checkout does, except that
    a link out of the repository leads nowhere. Submodules are empty. Consult
    each endpoint's links and submodules before relying on a path below them.
    Use the result only after a successful context exit verifies the trees.
    """
    with _checked_inputs():
        if not isinstance(selection, GitRangeSelection):
            raise DriftSnapshotError("Expected a resolved Git range")
        if any(isinstance(v, (str, bytes)) for v in (policy_paths, include_tests, required_specs)):
            raise DriftSnapshotError("Expected policy paths, specs and test languages as collections")
        if any(type(value) is not bool for value in (allow_partial, allow_links, capture_implementation)):
            raise DriftSnapshotError("Expected boolean capture policies")
        budget = CaptureBudget(timeout_seconds)
        trusted_helpers = tuple(trusted_helpers)
        include_tests = tuple(include_tests)
        if any(not isinstance(handle, PreparedHelperHandle) for handle in trusted_helpers):
            raise DriftSnapshotError("Expected only prepared helper handles")
        repo = Path(repository).resolve(strict=True)
        if scratch_parent is None:
            scratch_parent = Path("/tmp") if os.name == "posix" else Path(tempfile.gettempdir())
        parent = scratch_parent.resolve(strict=True)
        if parent.is_relative_to(repo) or any(
            parent.is_relative_to(handle.cache_root.resolve()) for handle in trusted_helpers
        ):
            raise DriftSnapshotError("Private scratch must be outside the repository and helpers")
        temporary = tempfile.TemporaryDirectory(prefix="wiki-drift-", dir=parent)
    host = current_host()
    with temporary as directory:
        work = Path(directory)
        with _checked_inputs():
            env = _environment(work)
            private = _PrivateHost(work, env)
        with (
            using_host(private), using_pack(CODE_DOCS_PACK),
            helper_policy("never", cache_dir=work / "cache"),
            helper_operation("never", fresh=True),
        ):
            trees: dict[Path, _Tree] = {}
            with _checked_inputs():
                result, node_runtime = with_progress(
                    None, _capture, repo, selection, policy_sha, policy_paths,
                    source_selection, include_tests, trusted_helpers, work, env, host, trees,
                    tuple(required_specs), allow_partial, budget, capture_implementation,
                    required_specs_from_base, observe_team_policy, allow_links,
                )
            yield result
            with _checked_inputs():
                for root, tree in trees.items():
                    _verify_tree(root, tree.files, tree.links)
                for endpoint in (result.base, result.head):
                    views = [endpoint.accepted]
                    if endpoint.proposed is not endpoint.accepted:
                        views.append(endpoint.proposed)
                    for view in views:
                        if not source_snapshot_matches_current_files(view.snapshot):
                            raise DriftSnapshotError("Source selection changed during comparison")
                for handle in trusted_helpers:
                    _validate_helper(handle, repo)
                if node_runtime is not None and _NodeRuntime.capture(node_runtime.executable) != node_runtime:
                    raise DriftSnapshotError("Node executable changed during comparison")

"""What the commits of a repository know about its wiki.

A merge leaves the index files of one branch and the pages of both. Git still
has the complete state of each side. Every index file that comes back from
there has to have exactly the content that the manifest names.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence, Set
from contextlib import suppress
from dataclasses import dataclass, field
from functools import cached_property
import hashlib
from itertools import chain
import json
from pathlib import Path
import re
import tempfile
from typing import NamedTuple

from llm_wiki_engine.filesystem_guard import atomic_write_guarded_bytes, ensure_guarded_directory, unlink_guarded_bytes
from llm_wiki_engine.knowledge_evidence import sha256_bytes
from llm_wiki_engine.knowledge_loader import load_knowledge_state
from llm_wiki_engine.knowledge_storage import MAX_EXPANDED_BYTES, ROOT_FILENAME, decode_bytes
from llm_wiki_engine.knowledge_storage_diagnostics import _git
from llm_wiki_engine.knowledge_storage_io import KnowledgeStorageError, _absolute_path, read_guarded
from llm_wiki_engine.knowledge_storage_lifecycle import _committed_inputs, is_storage_path, stored_object_paths
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME, governance_writer_lock, storage_writer_lock
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME, ManifestPageSource, SyncManifest
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind
from llm_wiki_engine.wiki_surface_index import SURFACE_INDEX_FILENAME

from .merge_conflicts import has_open_conflict, is_choice
from .unfinished_merges import Branch, Merge, commits_with_states, open_operation, unfinished_merges
from .wiki_git_policy import _git_environment

# The index files by the name of their hash in the manifest.
INDEX_FILES = {
    "surface_index_hash": SURFACE_INDEX_FILENAME,
    "knowledge_index_hash": ROOT_FILENAME,
    "maintenance_adoption_hash": ADOPTION_FILENAME,
}
_EARLIER_COMMITS = 32  # Looked through for a version of an index file.
EARLIER_EDITS = 6  # Looked through for the sync that has written a page.
_EARLIER_SYNCS = 6  # Looked through for a page that no commit has. Changes in the stash can lack their new files.
_LATEST_MERGES = 32  # Looked through for a state that a commit has taken from one of their branches.
_FILES_AT_ONCE = 500
_PARTIAL = "git-partial-clone"
_FOLDERS = (f"{PageKind.ENTITIES.value}/", f"{PageKind.MODULES.value}/")  # Those with the pages of classes and modules.
_STORES = (f"{DEFAULT_LAYOUT.manifest_objects}/", f"{DEFAULT_LAYOUT.knowledge_store}/")  # The folders with the objects of the index.


@dataclass(frozen=True)
class Automatic:
    """What Git makes of the wiki in a merge, before anybody has edited it. All versions are identities of Git."""

    # There are two during a merge, because the marks of a conflict have other names then. It is empty if this Git cannot tell.
    results: tuple[Mapping[str, str], ...] = ()
    # The files in conflict, with the version from before (1), and those of both sides (2 and 3) as far as they have one.
    conflicts: Mapping[str, Mapping[str, str]] = field(default_factory=dict)
    # Their texts with the marks of the conflicts. If Git has compared two pages with new names, one of the sides can have some as well.
    marked: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

    def result(self, name: str) -> frozenset[str]:
        return frozenset(files[name] for files in self.results if name in files)

    def versions(self, name: str) -> frozenset[str]:
        """Return the result for a page, and in a conflict also what somebody can take. For a renamed file, this is not what the branches have."""
        return self.result(name) | {*self.conflicts.get(name, {}).values()}

    def is_open(self, name: str, text: str) -> bool:
        """Whether a file has the conflicts as Git has left them. The names in its marks can be others."""
        return _without_names(text) in map(_without_names, self.marked.get(name, ()))

    def is_choice(self, name: str) -> bool:
        """Whether Git has asked which of two versions of a page is right."""
        return {"2", "3"} <= self.conflicts.get(name, {}).keys()


class Commit(NamedTuple):
    commit: str
    parents: tuple[str, ...]
    committed: int
    authored: int
    author: str  # With the time, which a copy of the commit keeps.
    title: str


class Edit(NamedTuple):
    """What somebody has made of a file after a merge."""

    before: bytes | None
    after: bytes | None
    commit: str | None = None  # Nobody has committed the last one yet.


class Change(NamedTuple):
    """What a commit has made of a file."""

    commit: str
    before: tuple[str | None, ...]  # As each of its parents has it.
    after: str | None


class WikiCommits:
    """Read files of a wiki as the commits of its repository have them."""

    def __init__(self, wiki_dir: str | Path):
        self.root = _absolute_path(Path(wiki_dir))
        self._manifests: dict[str, SyncManifest | None] = {}
        self._useful: dict[str, None] = {}  # Earlier commits that have known a page.
        self._listed: dict[str, dict[str, str]] = {}
        self._names: dict[str, tuple[Mapping[str, str], Set[str]]] = {}
        self.here: dict[str, str] = {}  # The names of files in the wiki for pages that the index calls otherwise.
        self._spellings: dict[Path, dict[str, str]] = {}
        self._pages: dict[str, dict[str, str]] = {}
        self._texts: dict[str, bytes | None] = {}
        self._files: dict[Path, bytes | None] = {}
        self._written: dict[str, tuple[bytes | None, bytes | None]] = {}
        self._automatic: dict[Merge, Automatic] = {}
        self._last_changes: dict[str, str | None] = {}
        self._edits: dict[str, bool] = {}
        self._added: dict[str, tuple[str, ...]] = {}  # Commits with the new files that belong to another one, as in the stash.
        self._is_combining = False  # Whether the texts of all branches are needed.
        self.has_missing_commits = False  # Whether Git cannot read a part of the history, and so nobody knows all picked commits.

    # Git

    def output(self, *arguments: str, maximum: int = MAX_EXPANDED_BYTES, input_bytes: bytes | None = None, missing: bool = False) -> bytes | None:
        """Return what a Git command says, or nothing if it has found nothing.

        Only a command that asks for something ``missing`` may fail. Otherwise,
        the texts of another branch could get lost without a word.
        """
        try:
            code, output = _git(self.root, [*arguments], maximum=maximum, input_bytes=input_bytes, environment=_environment())
        except (OSError, ValueError, RuntimeError) as exc:
            if isinstance(exc.__cause__, OSError):
                return None  # There is no Git.
            code = -1
        if code < 0 or code > 1 and not missing:
            if code > 1 and self.is_partial:
                raise self._incomplete()
            raise KnowledgeStorageError("git", f"'git {arguments[0]}' has {'not finished' if code < 0 else 'failed'}. Run this command again", code="git-check-incomplete")
        return None if code else output

    @cached_property
    def is_partial(self) -> bool:
        """Whether Git has left out files of earlier commits until somebody needs them. A sync does not use the network to get them."""
        return self.output("config", "--get-regexp", r"^remote\..*\.promisor$", missing=True) is not None

    def _incomplete(self) -> KnowledgeStorageError:
        return KnowledgeStorageError("git", "this partial clone lacks earlier versions of the wiki. Get them with 'git log --all --patch -- "
                                     f":/{(self.prefix or '').removesuffix('/')}', and then run this command again", code=_PARTIAL)

    def ids(self, *arguments: str) -> list[str]:
        output = self.output(*arguments)
        return [] if output is None else output.decode("ascii", "replace").split()

    @cached_property
    def _places(self) -> tuple[str, Path] | None:
        output = self.output("rev-parse", "--show-prefix", "--absolute-git-dir", missing=True) if self.root.is_dir() else None
        if output is None:
            return None
        prefix, _, directory = output.decode("utf-8", "surrogateescape").removesuffix("\n").partition("\n")
        return prefix, Path(directory)

    @property
    def prefix(self) -> str | None:
        """The place of the wiki in the repository, or nothing without one."""
        return self._places[0] if self._places is not None else None

    @property
    def directory(self) -> Path | None:
        """The folder in which Git keeps the state of this working tree."""
        return self._places[1] if self._places is not None else None

    @property
    def top(self) -> Path:
        """The folder of the repository that contains the wiki."""
        return self.root.parents[len(Path(self.prefix).parts) - 1] if self.prefix else self.root

    def pathspec(self, name: str) -> str:
        return f":(top,literal){self.prefix}{name}"

    def resolve(self, name: str) -> str | None:
        """Return the commit with a name, if the repository has it."""
        return next(iter(self.ids("rev-parse", "--verify", "--quiet", name + "^{commit}")), None)

    @cached_property
    def head(self) -> str | None:
        """Return the current commit."""
        return self.resolve("HEAD") if self._places is not None else None

    def parents(self, commit: str) -> list[str]:
        return self.ids("rev-list", "--parents", "--max-count=1", commit)[1:]

    def _log_of_all(self, *arguments: str) -> bytes | None:
        """Return what ``git log`` finds in everything that the repository still has, also in the commits from before a rebase."""
        output = self.output("log", "--all", "--reflog", *arguments, missing=True)
        if output is not None:
            return output
        # Git refuses all branches if one of them is broken, for example after a crash.
        named = [*self.ids("for-each-ref", "--format=%(objectname)"), *(self.output("log", "--walk-reflogs", "--format=%H", "HEAD", "--", missing=True) or b"").decode("ascii").split()]
        found = self.output("cat-file", "--batch-check=%(objecttype) %(objectname)", input_bytes="".join(f"{name}\n" for name in dict.fromkeys(named)).encode("ascii"))
        kinds = (row.split(" ") for row in (found or b"").decode("ascii", "replace").splitlines())
        output = self.output("log", "--stdin", *arguments, missing=not self.is_partial,
                             input_bytes="".join(f"{row[1]}\n" for row in kinds if row[0] in ("commit", "tag")).encode("ascii"))
        self.has_missing_commits |= output is None
        return output

    def history(self, *arguments: str, everywhere: bool = False) -> list[Commit]:
        """Return commits as ``git log`` finds them. Each one comes before its parents."""
        options = "--topo-order", "--format=%H%x00%P%x00%ct%x00%at%x00%at %ae%x00%s", *arguments
        output = (self._log_of_all(*options) if everywhere else self.output("log", *options)) or b""
        rows = (row.split("\0", 5) for row in output.decode("utf-8", "replace").split("\n") if row)
        # An old tool can have written a commit whose line about the author has no time.
        return [Commit(commit, tuple(parents.split()), int(committed or 0), int(authored or 0), author, title)
                for commit, parents, committed, authored, author, title in rows]

    def identities(self, names: Sequence[str]) -> list[str | None]:
        """Return the identities of many objects at once."""
        output = self.output("cat-file", "--batch-check=%(objectname)", input_bytes="".join(f"{name}\n" for name in names).encode("utf-8", "surrogateescape")) if names else None
        rows = (output or b"").decode("utf-8", "surrogateescape").split("\n")
        # If a partial clone lacks a file, its folder still names it.
        return [row if row and " " not in row else next(iter(self.ids("rev-parse", "--verify", "--quiet", name)), None) if self.is_partial else None
                for row, name in zip(rows, names)]

    def versions_of_wiki(self, commits: Sequence[str]) -> dict[str, tuple[str | None, str | None]]:
        """Return the identities of the manifest and of the whole wiki in many commits."""
        folder = (self.prefix or "").removesuffix("/")
        found = self.identities([name for commit in commits for name in (
            f"{commit}:{self.prefix}{MANIFEST_FILENAME}", f"{commit}:{folder}" if folder else f"{commit}^{{tree}}")])
        return {commit: (found[2 * number], found[2 * number + 1]) for number, commit in enumerate(commits)}

    def before(self, first: str, *others: str) -> tuple[str, ...]:
        """Return the last commits that a branch has in common with the others together."""
        return tuple(self.ids("merge-base", "--all", first, *others))

    def independent(self, commits: Iterable[str]) -> set[str]:
        """Return the commits that are not in the history of another one."""
        found = {*commits}
        return {*self.ids("merge-base", "--independent", *sorted(found))} if len(found) > 1 else found

    def last_change(self, commit: str) -> str | None:
        """Return the commit that has brought the manifest of this commit."""
        if commit in self._added:
            return commit  # Only there are all files of the index.
        if commit not in self._last_changes:
            self._last_changes[commit] = next(iter(self.ids("log", "--max-count=1", "--format=%H", commit, "--", self.pathspec(MANIFEST_FILENAME))), None)
        return self._last_changes[commit]

    def last_state(self, commit: str) -> str | None:
        """Return the commit that has brought the last new state of the wiki.

        Somebody can have taken the wiki from one of two branches after their
        merge. Such a commit only brings a state that another one already has.
        """
        last = self.last_change(commit)
        while last is not None:
            merged = [found for found in self.ids("rev-list", "--merges", "--first-parent", "--parents", f"--max-count={_LATEST_MERGES}", last) if found != last]
            now, *versions = self.identities([f"{found}:{self.prefix}{MANIFEST_FILENAME}" for found in (last, *merged)]) if merged else (None,)
            before = self.parents(last) if now is not None and now in versions else []
            if not before:
                break
            last = self.last_change(before[0])
        return last

    @cached_property
    def is_shallow(self) -> bool:
        """Whether Git does not have the earlier commits, as in the checkout of a CI job."""
        return self.head is not None and (self.output("rev-parse", "--is-shallow-repository") or b"").strip() == b"true"

    @cached_property
    def has_hidden_merge(self) -> bool:
        """Whether the current commit is a merge, but a shallow clone lacks the two commits before it."""
        text = self.output("cat-file", "commit", "HEAD") if self.is_shallow and not self.parents("HEAD") else None
        return text is not None and text.partition(b"\n\n")[0].count(b"\nparent ") > 1

    # Merges

    @cached_property
    def automatic_tree(self) -> dict[str, str] | None:
        """Return the identities of all files as Git has merged them before somebody has resolved the conflicts, if this Git keeps them."""
        return self.tree("AUTO_MERGE") if self.ids("rev-parse", "--verify", "--quiet", "AUTO_MERGE^{tree}") else None

    @property
    def is_rebasing(self) -> bool:
        return self.directory is not None and any((self.directory / folder).is_dir() for folder in ("rebase-merge", "rebase-apply"))

    @cached_property
    def operation(self) -> Merge | None:
        """Return what Git is combining at the moment."""
        merge = open_operation(self)
        if merge is not None and merge.added:
            self._added[merge.theirs] = merge.added
        return merge

    @cached_property
    def _unfinished(self) -> tuple[tuple[Merge, ...], tuple[Branch, ...]]:
        try:
            result = unfinished_merges(self)
        except KnowledgeStorageError as exc:
            if exc.code != _PARTIAL or self._has_two_states():
                raise
            result = (), ()  # As in a shallow clone, nothing tells about earlier merges.
        self._is_combining = bool(result[0])
        return result

    def _has_two_states(self) -> bool:
        """Whether both sides of the current merge have brought a state of their own, as far as a clone without earlier folders can tell."""
        sides = self.operation.sides if self.operation is not None else self.parents("HEAD")
        earlier = self.operation.earlier if self.operation is not None else self.before(*sides) if len(sides) > 1 else ()
        names = [f"{commit}:{self.prefix}{MANIFEST_FILENAME}" for commit in (*sides, *earlier)]
        output = self.output("cat-file", "--batch-check=%(objectname)", input_bytes="".join(f"{name}\n" for name in names).encode("utf-8", "surrogateescape"))
        rows = [None if " " in row else row for row in (output or b"").decode("utf-8", "surrogateescape").splitlines()]
        return len({*rows[:len(sides)]} - {*rows[len(sides):], None}) > 1

    @property
    def merges(self) -> tuple[Merge, ...]:
        """Return the merges of several states that no sync has combined yet, the latest one first."""
        return self._unfinished[0]

    @property
    def branches(self) -> tuple[Branch, ...]:
        """Return the branches of these merges in the order in which a sync has to add them. The first one is the current branch."""
        return self._unfinished[1]

    @property
    def sides(self) -> tuple[str, ...]:
        """Return both commits of the latest unfinished merge, ours first. Otherwise, return the current one."""
        return self.merges[0].sides if self.merges else (self.head,) if self.head is not None else ()

    def other_states(self) -> list[tuple[int, SyncManifest, str | None]]:
        """Return the states that a sync has to combine with the one in the wiki.

        Each one comes with its place in the order of the branches, and with the
        commit from before it.
        """
        found: dict[str, tuple[int, SyncManifest, str | None]] = {}
        for number, branch in enumerate(self.branches):
            if not self.has_state(branch.commit) and (manifest := self.manifest(branch.commit)) is not None:
                found.setdefault(branch.commit, (number, manifest, branch.base or self.branches[1].base))
        return [*found.values()]

    def open_conflicts(self) -> tuple[list[str], list[str]]:
        """Return the files with conflict marks, those of the wiki first and then all others of the repository.

        Files that somebody has staged with their marks only count in the wiki,
        and only right after a merge.
        """
        output = self.output("ls-files", "--unmerged", "--full-name", "-z", "--", ":/") if self.prefix is not None else None
        unmerged = {row.partition("\t")[2] for row in (output or b"").decode("utf-8", "surrogateescape").split("\0") if row}
        staged: set[str] = set()
        if self.operation is not None or self.merges:
            found = self.output("grep", "--basic-regexp", "--files-with-matches", "--full-name", "-z", "-e", "^<<<<<<<", "--", "*.md", "*.json")
            staged = {name for name in (found or b"").decode("utf-8", "surrogateescape").split("\0") if name}
        prefix = self.prefix or ""
        result: tuple[list[str], list[str]] = [], []
        for path in sorted(unmerged | staged):
            if self.merges and path.removeprefix(prefix).startswith(_STORES):
                continue  # The name of a stored object tells which content is right, so nobody has to decide.
            data = self._content(self.top / path)
            # A page can show conflict marks as an example, but not if Git knows about the conflict.
            if data is not None and has_open_conflict(data.decode("utf-8", "replace"), path in unmerged or path.endswith(".json")):
                result[not path.startswith(prefix)].append(path)
        return result

    # Files

    def _content(self, path: Path) -> bytes | None:
        """Read each file only once, so that all decisions fit together."""
        if path not in self._files:
            self._files[path] = _content(path)
        return self._files[path]

    def file(self, name: str) -> bytes | None:
        """Return a file of the wiki as it was at the first look at it."""
        return self._content(self.root / self.here.get(name, name))

    def is_unchanged(self, name: str) -> bool:
        """Whether a file of the wiki is still as it was at the first look at it."""
        return _content(self.root / name) == self._content(self.root / name)

    def find_recorded(self, folders: Iterable[str], pages: Set[str]) -> None:
        """Find the files of pages that the index calls otherwise, as in a commit from a system that does not tell upper from lower case."""
        # On such a system, only Git knows the other name.
        files = {f"{folder}{file.name}" for folder in folders for file in (self.root / folder).glob("*.md")} if self.is_case_sensitive else {
            name for name in self.pages("HEAD") if name.startswith((*folders,))}
        if unknown := files - pages:
            missing = {portable_path_key(page): page for page in pages - files}
            self.here = {missing[key]: file for file in unknown if (key := portable_path_key(file)) in missing}
        if not self.is_case_sensitive and self.head is not None:
            self.here |= self._names_in("HEAD")[0]

    def spelled(self, name: str) -> str:
        """Return the name that a file of the wiki really has. On some systems, it can differ from the given one in its case."""
        if self.is_case_sensitive:
            return self.here.get(name, name)
        folder = (self.root / name).parent
        if folder not in self._spellings:
            self._spellings[folder] = {portable_path_key(file.name): file.name for file in folder.iterdir()} if folder.is_dir() else {}
        own = Path(name).name
        return name.removesuffix(own) + self._spellings[folder].get(portable_path_key(own), own)

    def _write(self, name: str, data: bytes | None) -> None:
        path, before = self.root / name, _content(self.root / name)
        if data is not None:
            ensure_guarded_directory(path.parent)
            if before is not None and not self.is_case_sensitive and self.spelled(name) != name:
                unlink_guarded_bytes(path, expected=before)  # Otherwise, the file would keep its name.
                before = None
            self._spellings.pop(path.parent, None)
            atomic_write_guarded_bytes(path, data, mode=0o644, expected_existing=before)
        elif before is not None:
            unlink_guarded_bytes(path, expected=before)
        self._files[path] = data

    def write(self, files: Mapping[str, bytes | None]) -> None:
        """Write files of the wiki, or remove those without a content, unless somebody has changed one of them or the manifest since the decision about them."""
        with governance_writer_lock(self.root), storage_writer_lock(self.root):
            for name in (MANIFEST_FILENAME, *files):
                if not self.is_unchanged(name):
                    raise KnowledgeStorageError(name, "changed while this command was reading the wiki, so run it again", code="storage-mutation")
            # The index comes last, so that it never names an object that is still missing.
            for name, data in sorted(files.items(), key=lambda item: (item[0] in INDEX_FILES.values(), item[0])):
                self._written[name] = self._written[name][0] if name in self._written else self._content(self.root / name), data
                self._write(name, data)

    def undo(self) -> None:
        """Give the wiki the files back that it had before ``write``, as far as nobody has changed them since."""
        if not self._written:
            return
        with governance_writer_lock(self.root), storage_writer_lock(self.root):
            for name, (before, data) in self._written.items():
                if _content(self.root / name) == data:
                    self._write(name, before)
            self._written.clear()

    def is_one_file(self, name: str, other: str) -> bool:
        """Whether two names stand for the same file here."""
        try:
            return (self.root / name).samefile(self.root / other)
        except OSError:
            return False

    @cached_property
    def is_case_sensitive(self) -> bool:
        """Whether two names that only differ in case can be two files here."""
        return not self.is_one_file(MANIFEST_FILENAME, MANIFEST_FILENAME.upper())

    def read(self, commit: str, name: str) -> bytes | None:
        if commit not in self._listed and commit not in self._added:
            return self._object(f"{commit}:{self.prefix}{name}")
        return self._blob(self.files(commit).get(name))

    def _object(self, name: str) -> bytes | None:
        output = self.output("cat-file", "--batch", input_bytes=f"{name}\n".encode("utf-8", "surrogateescape"))
        return next(iter(_blobs(output or b"").values()), None)

    def _blob(self, identity: str | None) -> bytes | None:
        """Return a text that a commit has."""
        if identity is None:
            return None
        if identity not in self._texts:
            self._texts[identity] = self._object(identity)
        if self._texts[identity] is None and self._is_combining and self.is_partial:
            raise self._incomplete()
        return self._texts[identity]

    def prepare(self, versions: Iterable[tuple[str, str]]) -> None:
        """Read many files of commits at once, because each call of Git takes time."""
        wanted = sorted({identity for commit, name in versions if (identity := self.files(commit).get(name)) is not None} - self._texts.keys())
        for start in range(0, len(wanted), _FILES_AT_ONCE):
            part = wanted[start:start + _FILES_AT_ONCE]
            try:
                output = self.output("cat-file", "--batch", input_bytes="".join(f"{identity}\n" for identity in part).encode("ascii")) or b""
            except KnowledgeStorageError:
                continue  # Together they are too large, or it takes too long. Then each of them is read when somebody needs it.
            self._texts |= _blobs(output)

    def version(self, name: str, stage: int) -> bytes | None:
        """Return a file as it was before an open merge (1), or as one of both sides has it (2 and 3)."""
        return self._object(f":{stage}:{self.prefix}{name}") if self.prefix is not None else None

    def files(self, commit: str) -> dict[str, str]:
        """Return the identities of all files that the wiki has in a commit."""
        if commit not in self._listed:
            rows = (self.output("ls-tree", "-r", "-z", "--full-tree", part, "--", self.prefix or ".") for part in (commit, *self._added.get(commit, ())))
            self._listed[commit] = self._rows(b"".join(row or b"" for row in rows).decode("utf-8", "surrogateescape"))
        return self._listed[commit]

    def pages(self, commit: str) -> dict[str, str]:
        """Return the identities of the Markdown files that the wiki has in a commit."""
        if commit not in self._pages:
            self._pages[commit] = _markdown(self.files(commit))
        return self._pages[commit]

    def git_name(self, commit: str, page: str) -> str:
        """Return the name that a page of the index has in a commit.

        If only the case of a name changes, Git keeps the old one on systems
        that do not tell both apart.
        """
        return self._names_in(commit)[0].get(page, page)

    def _names_in(self, commit: str) -> tuple[Mapping[str, str], Set[str]]:
        """Return the names in Git of the pages that the index of a commit calls otherwise, and the files that do not count."""
        if commit not in self._names:
            manifest, files = self.manifest(commit), self.files(commit)
            recorded = manifest.page_source_mappings if manifest is not None else {}
            unknown = [name for name in files if name not in recorded and name.startswith(_FOLDERS) and name.endswith(".md")]
            pages = {portable_path_key(page): page for page in recorded} if unknown else {}
            names, others = dict[str, str](), set[str]()
            for name in unknown:
                page = pages.get(portable_path_key(name))
                if page is not None and (page not in files or self._is_newer(commit, name, page, recorded[page])):
                    names[page] = name
                    others.add(page)
            self._names[commit] = names, others
        return self._names[commit]

    def _is_newer(self, commit: str, name: str, page: str, owner: ManifestPageSource) -> bool:
        """Whether Git has two names for one page, and has only updated the one that the index does not know."""
        from .described_pages import declaration, page_declaration

        if page_declaration(name, self.read(commit, name) or b"") != declaration(owner):
            return False  # It is another page.
        rows = self.output("log", "--first-parent", "-m", "--max-count=1", "--format=", "--name-only", "-z", commit, "--", self.pathspec(name), self.pathspec(page)) or b""
        return {row.strip("\n") for row in rows.decode("utf-8", "surrogateescape").split("\0")} - {""} == {f"{self.prefix}{name}"}

    def read_page(self, commit: str, page: str) -> bytes | None:
        """Return a page by its name in the index of a commit."""
        return self.read(commit, self.git_name(commit, page))

    def recorded_pages(self, commit: str) -> dict[str, str]:
        """Return the identities of the Markdown files in a commit by the names in its index."""
        pages, (names, others) = self.pages(commit), self._names_in(commit)
        known = {name: page for page, name in names.items()}
        return {known.get(name, name): identity for name, identity in pages.items() if name not in others} if known else pages

    def _rows(self, output: str) -> dict[str, str]:
        rows = (row.partition("\t") for row in output.split("\0") if row)
        return {name[len(self.prefix or ""):]: head.split(" ")[2] for head, _, name in rows}

    def tree(self, commit: str) -> dict[str, str]:
        """Return the identities of all files in a commit."""
        rows = (row.partition("\t") for row in (self.output("ls-tree", "-r", "-z", "--full-tree", commit) or b"").decode("utf-8", "surrogateescape").split("\0"))
        return {path: head.split(" ")[2] for head, _, path in rows if path}

    def differences(self, first: str, second: str) -> dict[str, str | None]:
        """Return the files of the repository that differ between two commits, with their identity in the second one."""
        output = self.output("diff-tree", "-r", "-z", "--no-renames", "--no-abbrev", first, second) or b""
        rows = output.decode("utf-8", "surrogateescape").split("\0")
        return {path: None if head.split(" ")[3].strip("0") == "" else head.split(" ")[3] for head, path in zip(rows[::2], rows[1::2])}

    def has_version(self, name: str, identity: str | None) -> bool:
        """Whether the wiki has this version of a file. Without an identity, it must not have the file."""
        return self.has_file(f"{self.prefix or ''}{self.here.get(name, name)}", identity)

    def has_file(self, path: str, identity: str | None) -> bool:
        """Whether the working tree has this version of a file of the repository."""
        data = self._content(self.top / path)
        return data is None if identity is None else data is not None and self.is_stored_as(data, {identity})

    @staticmethod
    def is_stored_as(data: bytes, identities: Set[str]) -> bool:
        """Whether Git stores a text under one of these identities."""
        kinds = {"sha1" if len(identity) == 40 else "sha256" for identity in identities}
        return any(hashlib.new(kind, b"blob %d\0" % len(text) + text, usedforsecurity=False).hexdigest() in identities
                   for kind in kinds for text in {data, _with_plain_line_ends(data)})

    def changes(self, name: str, count: int = _EARLIER_COMMITS, *starts: str) -> list[str]:
        """Return the last commits that changed a file, on all sides or before some commits. Git leaves out a branch if its merge has kept nothing of it."""
        return self.ids("log", f"--max-count={count}", "--format=%H", *(starts or self.sides), "--", self.pathspec(name)) if starts or self.sides else []

    def _writers(self, name: str, count: int) -> Iterator[str]:
        """Yield the last commits that changed a file, first those of this branch and then all that the repository still has.

        After a squash or a rebase, the commits of the other branch are only there.
        """
        yield from self.changes(name, count)
        yield from (self._log_of_all(f"--max-count={count}", "--format=%H", "--", self.pathspec(name)) or b"").decode("ascii").split() if self.head is not None else ()

    def versions(self, name: str) -> Iterator[tuple[str, bytes]]:
        """Yield the commits with a version of a file, from the most likely one on."""
        seen = set()
        for commit in chain(self.sides, (self.head,) if self.head is not None else (), self._writers(name, _EARLIER_COMMITS)):
            if commit not in seen and (data := self.read(commit, name)) is not None:
                yield commit, data
            seen.add(commit)

    def automatic(self, merge: Merge) -> Automatic:
        """Return what Git makes of the pages in a merge."""
        if merge not in self._automatic:
            self._automatic[merge] = self._repeated(merge)
        return self._automatic[merge]

    def _repeated(self, merge: Merge) -> Automatic:
        """Repeat a merge without leaving anything in the repository."""
        results: list[Mapping[str, str]] = []
        conflicts: dict[str, dict[str, str]] = {}
        marked: dict[str, tuple[str, ...]] = {}
        if merge.in_progress and self.automatic_tree is not None:
            results.append(self.files("AUTO_MERGE"))
        objects = self.output("rev-parse", "--path-format=absolute", "--git-path", "objects")
        if objects is not None:
            with tempfile.TemporaryDirectory() as folder:
                environment = _environment() | {
                    "GIT_OBJECT_DIRECTORY": folder, "GIT_ALTERNATE_OBJECT_DIRECTORIES": objects.decode("utf-8", "surrogateescape").strip()}

                def output(*arguments: str, input_bytes: bytes | None = None) -> bytes:
                    try:
                        # In another folder, Git would tell the files in conflict from there.
                        code, data = _git(self.top, [*arguments], maximum=MAX_EXPANDED_BYTES, input_bytes=input_bytes, environment=environment)
                    except (OSError, ValueError, RuntimeError):
                        return b""
                    return data if code == 0 or code == 1 and arguments[0] == "merge-tree" else b""

                # Only Git 2.38 and later can do this.
                merged = output("merge-tree", "--write-tree", "--no-messages", "-z", *merge.options, *merge.sides)
                tree, *rows = merged.decode("utf-8", "surrogateescape").split("\0")
                if tree:
                    files = output("ls-tree", "-r", "-z", "--full-tree", tree, "--", self.prefix or ".")
                    results.append(self._rows(files.decode("utf-8", "surrogateescape")))
                for head, _, path in (row.partition("\t") for row in rows if row):
                    if path.startswith(self.prefix or ""):
                        _, identity, stage = head.split(" ")
                        conflicts.setdefault(path[len(self.prefix or ""):], {})[stage] = identity
                made = {name: [identity for identity in (results[-1].get(name), *stages.values()) if identity] for name, stages in conflicts.items()} if results else {}
                texts = _blobs(output("cat-file", "--batch", input_bytes="".join(f"{identity}\n" for found in made.values() for identity in found).encode("ascii")))
                marked = {name: tuple(_text(texts[identity]) for identity in found if b"<<<<<<<" in texts.get(identity, b"")) for name, found in made.items()}
        if len(results) > 1 and merge.in_progress:
            # The options of the merge can make a difference, and so can the way in which Git shows a conflict.
            self.prepare(("AUTO_MERGE", name) for name in conflicts)
            marked = {name: (*marked.get(name, ()), _text(data)) for name in conflicts if (data := self.read("AUTO_MERGE", name)) is not None}
        return Automatic(tuple(results), conflicts, marked)

    @cached_property
    def _steps(self) -> dict[str, Merge]:
        """The merges and copied commits on the way to the current one, by their results."""
        return {step.result: step for merge in self.merges for step in (merge, *merge.steps) if step.result is not None and (step is not merge or not merge.steps)}

    def _step(self, commit: str) -> Merge | None:
        """Return what Git has combined in a commit, unless a person has made it."""
        if commit not in self._steps and len(parents := self.parents(commit)) == 2:
            self._steps[commit] = Merge(parents[0], parents[1], self.before(*parents), commit)
        return self._steps.get(commit)

    @cached_property
    def _changes(self) -> dict[str, list[Change]]:
        """What has happened to the files of the wiki since the first of the unfinished merges, the latest change first.

        What a merge has only taken from one side is no change. If somebody has
        rebased or squashed a branch again, this includes what they have
        written on it since the merge before.
        """
        heads = ["HEAD", *([self.operation.theirs] if self.operation is not None and not self.operation.options else []), *(merge.theirs for merge in self.merges)]
        output = self.output("log", "--full-history", "--topo-order", "-c", "--raw", "-z", "--no-abbrev", "--no-renames", "--format=%x01%H", *heads,
                             *(f"^{branch.commit}" for branch in self.branches), "--", f":(top){self.prefix or '.'}") if self.branches else None
        found: dict[str, list[Change]] = {}
        for block in (output or b"").decode("utf-8", "surrogateescape").split("\1")[1:]:
            commit, *rows = block.split("\0")
            rows = [row.lstrip("\n") for row in rows if row.strip("\n")]
            for head, path in zip(rows[::2], rows[1::2]):
                parents = len(head) - len(head.lstrip(":"))
                versions = [identity if identity.strip("0") else None for identity in head.split(" ")[parents + 1:2 * parents + 2]]
                found.setdefault(path[len(self.prefix or ""):], []).append(Change(commit, tuple(versions[:-1]), versions[-1]))
        return found

    def _made(self, name: str, identity: str | None) -> Change | None:
        """Return the change that a version of a file comes from, unless one of the branches has it already."""
        return next((change for change in self._changes.get(name, ()) if change.after == identity), None)

    @cached_property
    def _changing(self) -> frozenset[str]:
        """The commits with these changes. None of the branches has them."""
        return frozenset(change.commit for changes in self._changes.values() for change in changes)

    def _original(self, commit: str) -> str | None:
        """Return the commit that Git has copied, if none of the branches has it."""
        step = self._step(commit)
        return step.theirs if step is not None and step.options and step.theirs in self._changing else None

    def _is_edit(self, commit: str) -> bool:
        """Whether somebody has changed single files in a commit. Otherwise, it combines two branches or takes the wiki of one of them."""
        if commit not in self._edits:
            if (original := self._original(commit)) is not None:
                return self._edits.setdefault(commit, self._is_edit(original))
            changed = {name: change.after for name, changes in self._changes.items() for change in changes if change.commit == commit}
            self._edits[commit] = self._step(commit) is None and MANIFEST_FILENAME not in changed and not any(
                self.files(commit) == files or files.items() <= self.files(commit).items() and all(files.get(name, "") == after for name, after in changed.items())
                for files in (self.files(branch.commit) for branch in self.branches))
        return self._edits[commit]

    def _has_edited(self, name: str, change: Change) -> bool:
        """Whether a person has changed a file. Git can also have put the copy of their commit into another file."""
        original = self._original(change.commit)
        return self._is_edit(change.commit) and (original is None or any(other.commit == original for other in self._changes.get(name, ())))

    @cached_property
    def _is_edited_now(self) -> bool:
        """Whether changes that nobody has committed yet are edits as well. In an open merge, Git or the person who resolves it has made them."""
        def is_taken(files: Mapping[str, str]) -> bool:
            """Whether somebody has replaced the wiki by the one of a branch, or has put its files over the others."""
            if not all(self.has_version(name, identity) for name, identity in files.items()):
                return False
            others = {name: identity for name, identity in self.files("HEAD").items() if name not in files}
            return all(self.has_version(name, identity) for name, identity in others.items()) or all(self.file(name) is None for name in others)

        return self.operation is None and self.has_state("HEAD") and not any(is_taken(self.files(branch.commit)) for branch in self.branches)

    def edits(self, name: str) -> Iterator[Edit]:
        """Yield each change of a file that somebody has made since the first of the unfinished merges, the latest one first."""
        name = self.here.get(name, name)
        identity = self.files("HEAD").get(name)
        if not self.has_version(name, identity) and self._is_edited_now and not self._has_other_name(name):
            yield Edit(self._blob(identity), self.file(name))
        for change in self._changes.get(name, ()):
            # The copy of a commit also shows what somebody has decided in a conflict, and only the original what they have written.
            if self._is_edit(change.commit) and self._original(change.commit) is None:
                yield Edit(self._blob(change.before[0]), self._blob(change.after), change.commit)

    def edited_files(self) -> list[str]:
        """Return the files that somebody has changed in a commit since the first of the unfinished merges."""
        return sorted(name for name, changes in self._changes.items() if any(self._is_edit(change.commit) for change in changes))

    def is_changed_later(self, name: str) -> bool:
        """Whether a commit after the last merge that has touched a file has changed or removed it, but not the index."""
        name = self.here.get(name, name)
        versions = [self.files("HEAD").get(name)]
        if self.operation is not None and not self.operation.options:
            versions.append(self.files(self.operation.theirs).get(name))
        for version in versions:
            if self.has_version(name, version):
                change = self._made(name, version)
                return change is not None and self._has_edited(name, change)
        return self._is_edited_now and not self._has_other_name(name)

    def _has_other_name(self, name: str) -> bool:
        """Whether a file is unchanged under another name that Git has for it, on a system that does not tell upper from lower case."""
        return not self.is_case_sensitive and any(other != name and self.has_version(other, self.files("HEAD")[other]) for other in self._names_here[portable_path_key(name)])

    @cached_property
    def _names_here(self) -> dict[str, list[str]]:
        found = defaultdict[str, list[str]](list)
        for name in self.files("HEAD"):
            found[portable_path_key(name)].append(name)
        return found

    def has_no_question(self, path: str) -> bool:
        """Whether Git has left marks in a page without two versions of it.

        If both branches have renamed a page, Git puts the lines of both into
        each new file. Somebody who takes the wiki from one branch keeps the
        file of the other one.
        """
        name = path.removeprefix(self.prefix or "")
        if not self.merges or not name.startswith(_FOLDERS):
            return False
        merge = self.merges[0]
        automatic, data = self.automatic(merge), self.file(name)
        if data is None or not self.is_stored_as(data, automatic.result(name)) and not automatic.is_open(name, _text(data)):
            return False
        stages = automatic.conflicts.get(name, {})
        # If one of them has renamed the page, somebody who takes the wiki from the other one has its version under the old name.
        return not automatic.is_choice(name) or any(
            identity == stages[stage] and other != name and self.has_version(other, identity)
            for stage, commit in zip("23", merge.sides) for other, identity in self.pages(commit).items())

    def is_made_by_git(self, name: str, now: bytes) -> bool | None:
        """Whether only Git has changed a page since the first of the unfinished merges, and nobody has edited what it has made.

        A rebase takes one commit after the other, and several merges can have
        followed each other. Return nothing if this Git cannot tell. Whose lines
        somebody takes in a conflict is no edit, and Git also does this itself
        if it gets an option such as ``-X ours``.
        """
        def is_known(merge: Merge, data: bytes) -> bool | None:
            automatic = self.automatic(merge)
            both = (self.pages(commit).get(name) for commit in merge.sides)
            if not automatic.results:
                return None
            return self.is_stored_as(data, automatic.versions(name) | {page for page in both if page is not None}) or any(
                is_choice(_text(data), text) for text in automatic.marked.get(name, ()))

        def is_made(version: str | None, start: int = 0) -> bool | None:
            # A page can get an earlier version again, so this only looks further back.
            place, change = next(((n, change) for n, change in enumerate(self._changes.get(name, ())) if n >= start and change.after == version), (0, None))
            if version is None or change is None or any(self.pages(branch.commit).get(name) == version for branch in self.branches):
                return True  # The page has come with a merge, or one of the branches has it like this.
            if self._has_edited(name, change):
                return False
            step, data = self._step(change.commit), self._blob(version)
            return is_known(step, data) and are_made(change.before, place + 1) if step is not None and data is not None else False

        def are_made(versions: Iterable[str | None], start: int = 0) -> bool | None:
            results = [is_made(version, start) for version in versions]
            return False if False in results else None if None in results else True

        name = self.here.get(name, name)
        after = self.pages("HEAD").get(name)
        if self.operation is None:
            return after is not None and self.is_stored_as(now, {after}) and is_made(after)
        return is_known(self.operation, now) and are_made((after, *(
            () if self.operation.options else (self.pages(self.operation.theirs).get(name),))))

    # States

    @staticmethod
    def is_manifest(data: bytes | None) -> bool:
        """Whether a manifest has no conflict marks or other damage."""
        return _recorded_hashes(data) is not None

    @staticmethod
    def is_same_text(left: bytes | None, right: bytes | None) -> bool:
        return is_same_text(left, right)

    def has_state(self, commit: str) -> bool:
        """Whether the wiki has the manifest of a commit."""
        return is_same_text(self.read(commit, MANIFEST_FILENAME), self.file(MANIFEST_FILENAME))

    def manifest(self, commit: str) -> SyncManifest | None:
        """Return the state of the wiki in a commit, if it is complete and this version can read it."""
        if commit not in self._manifests:
            self._manifests[commit] = self._load(commit)
        return self._manifests[commit]

    def _load(self, commit: str) -> SyncManifest | None:
        def read(name: str, maximum: int) -> bytes:
            # Most of its objects are in the wiki as well, unless a merge has damaged them.
            with suppress(OSError, ValueError):
                if is_intact(name, data := read_guarded(self.root / name, maximum).content):
                    return data
            if (data := self.read(commit, name)) is None:
                raise FileNotFoundError(name)
            return data

        raw = self.read(commit, MANIFEST_FILENAME)
        if raw is None:
            return None
        commit = self.last_change(commit) or commit  # A later one can have removed some of the objects.
        self.prepare((commit, name) for name in self.files(commit) if name.startswith(f"{DEFAULT_LAYOUT.manifest_objects}/") and not (self.root / name).exists())
        try:
            return SyncManifest.from_payload(decode_bytes(raw, limit=MAX_EXPANDED_BYTES, field="manifest"), object_reader=read)
        except (OSError, TypeError, ValueError):
            return None

    def state_with_page(self, path: str, source: str, name: str | None) -> SyncManifest | None:
        """Return an earlier state that has recorded a page for this class or module.

        Somebody can have edited the page since the sync that has written it.
        One sync has often written several pages.
        """
        for commit in chain(tuple(self._useful), self._writers(path, EARLIER_EDITS), self._writers(MANIFEST_FILENAME, _EARLIER_SYNCS)):
            manifest = self.manifest(commit)
            if manifest is not None and is_about(manifest.page_source_mappings.get(path), source, name):
                self._useful[commit] = None
                return manifest
        return None


def _environment() -> dict[str, str]:
    """Return the environment for Git, without what would give the paths in a call another meaning."""
    return {name: value for name, value in _git_environment(preserve_index=True).items() if not name.endswith("_PATHSPECS")}


def is_intact(name: str, data: bytes) -> bool:
    """Whether a stored object of the index has the content that its name stands for."""
    return Path(name).name.startswith(hashlib.sha256(data).hexdigest())


def is_about(owner: ManifestPageSource | None, source: str, name: str | None) -> bool:
    return owner is not None and (owner.source_path, owner.entity_name) == (source, name)


def _markdown(files: Mapping[str, str]) -> dict[str, str]:
    return {name: identity for name, identity in files.items() if name.endswith(".md")}


def _blobs(output: bytes) -> dict[str, bytes]:
    """Return the texts that ``git cat-file --batch`` has found, by their identities."""
    found, place = {}, 0
    while (end := output.find(b"\n", place)) >= 0:
        identity, *kind = output[place:end].decode("ascii", "replace").split(" ")
        if len(kind) != 2 or kind[0] != "blob":  # The repository does not have it.
            place = end + 1
            continue
        size = int(kind[1])
        found[identity] = output[end + 1:end + 1 + size]
        place = end + size + 2
    return found


def _text(data: bytes) -> str:
    return data.decode("utf-8", "replace")


def _without_names(text: str) -> str:
    """Return a text with the marks of its conflicts, but without the names of branches and commits behind them."""
    return re.sub(r"(?m)^(<{7,}|\|{7,}|>{7,}) .*$", r"\1", text.replace("\r\n", "\n"))


def _with_plain_line_ends(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def is_same_text(left: bytes | None, right: bytes | None) -> bool:
    """Whether two files have the same text. A checkout can have other line ends than the commit, as on Windows."""
    return left == right or left is not None and right is not None and _with_plain_line_ends(left) == _with_plain_line_ends(right)


def _has_hash(data: bytes | None, expected: str) -> bool:
    return data is not None and expected in (sha256_bytes(data), sha256_bytes(_with_plain_line_ends(data)))


def _content(path: Path) -> bytes | None:
    try:
        return read_guarded(path, MAX_EXPANDED_BYTES).content
    except (OSError, ValueError):
        return None


def _recorded_hashes(manifest: bytes | None) -> Mapping[str, str] | None:
    """Return the hashes of the index files, unless the manifest itself is damaged."""
    try:
        value = json.loads(manifest or b"")
        return value.get("artifact_hashes") if isinstance(value, dict) and isinstance(value.get("version"), int) else None
    except ValueError:
        return None


def lost_state_files(commits: WikiCommits) -> dict[str, bytes | None]:
    """Return what the manifest of the wiki needs and the wiki does not have, because a merge has mixed or removed it.

    A file without a content has to go. Return nothing if the files are damaged
    in another way. That is not for a sync to repair.
    """
    hashes = _recorded_hashes(commits.file(MANIFEST_FILENAME))
    broken = [name for key, name in INDEX_FILES.items() if hashes and key in hashes and not _has_hash(commits.file(name), hashes[key])]
    if not broken and not commits.merges:
        return {**_removed_objects(commits)}
    needed: dict[str, bytes | None] = {}
    for key, name in INDEX_FILES.items():
        if name not in broken or hashes is None:
            continue
        unknown = set((commits.file(name) or b"").splitlines()) if not commits.merges else set()
        for _, data in commits.versions(name):
            if name not in needed and _has_hash(data, hashes[key]):
                needed[name] = data
            # In a file that a merge has mixed, each line comes from one of its versions.
            unknown.difference_update(data.splitlines())
            if name in needed and not unknown:
                break
        if name not in needed or unknown or not commits.merges and commits.file(name) is None:
            return {}
    commit = next((commit for commit, data in commits.versions(MANIFEST_FILENAME) if is_same_text(data, commits.file(MANIFEST_FILENAME))), None)
    # If somebody has taken only the index of a branch, that commit lacks the objects. The branch has them.
    for start in dict.fromkeys((commit, *(branch.commit for branch in commits.branches if commits.has_state(branch.commit)))):
        needed |= _stored_objects(commits, start) if start is not None else {}
    return needed | _damaged_objects(commits)


def _damaged_objects(commits: WikiCommits) -> dict[str, bytes | None]:
    """Return the stored objects that a merge has mixed, or has put into the wrong folder.

    If both branches have cleaned up, Git takes new objects for new names of
    removed ones, and their folders for new names of other folders.
    """
    names = {name: branch.commit for branch in commits.branches for name in commits.files(branch.commit) if is_storage_path(name)}
    result: dict[str, bytes | None] = {
        name: data for name, commit in names.items() if (now := commits.file(name)) is not None and not is_intact(name, now)
        and (data := commits.read(commit, name)) is not None}
    with suppress(OSError, ValueError):
        for name in stored_object_paths(commits.root)[1]:
            folder, _, file = name.rpartition("/")
            if is_storage_path(f"{folder.rpartition('/')[0]}/{file[:2]}/{file}"):
                result[name] = None
    return result


def _removed_objects(commits: WikiCommits) -> dict[str, bytes]:
    """Return the objects of the current state if a later commit has removed them, for example by reverting the one that had brought them."""
    head = commits.head
    try:
        objects = _stored_objects(commits, head) if head is not None and commits.has_state(head) and commits.last_change(head) != head else {}
    except KnowledgeStorageError as exc:
        if exc.code != _PARTIAL:
            raise
        objects = {}  # Nothing tells about earlier commits. If the index lacks something, the sync says so.
    if objects:
        with suppress(OSError, ValueError):
            if load_knowledge_state(commits.root).validated_artifacts is not None:
                return {}  # Somebody has only cleaned up.
    return objects


def last_state_files(commits: WikiCommits) -> dict[str, bytes]:
    """Return the last state of a branch, if the wiki has an earlier one from there.

    Git can have copied its commits one by one, or another branch can have
    started from this one. The index can then come from a commit in between.
    """
    if not commits.merges or any(commits.has_state(branch.commit) for branch in commits.branches):
        return {}
    commit = next(filter(commits.has_state, commits_with_states(commits.merges)), None)
    # Somebody can also have removed it, or the merge has damaged it.
    branch = commits.branches[0] if commit is None else next((branch for branch in commits.branches if commits.before(commit, branch.commit) == (commit,)), None)
    root = commits.read(branch.commit, MANIFEST_FILENAME) if branch is not None else None
    files = state_files(commits, branch.commit, _recorded_hashes(root) or {}) if branch is not None else None
    return {**files, MANIFEST_FILENAME: root} if files is not None and root is not None else {}


def _stored_objects(commits: WikiCommits, commit: str) -> dict[str, bytes]:
    """Return the stored objects for the state of a commit that the wiki lacks."""
    commit = commits.last_change(commit) or commit  # A later one can have removed some of them, for example by reverting another one.
    names = [name for name in commits.files(commit) if is_storage_path(name) and not (commits.root / name).exists()]
    commits.prepare((commit, name) for name in names)
    return {name: data for name in names if (data := commits.read(commit, name)) is not None}


def state_files(commits: WikiCommits, commit: str, hashes: Mapping[str, str]) -> dict[str, bytes] | None:
    """Return the index files and stored objects of a commit that the wiki lacks or has with other content."""
    needed: dict[str, bytes] = {}
    for key, name in INDEX_FILES.items():
        expected = hashes.get(key)
        if expected is None or _has_hash(commits.file(name), expected):
            continue
        data = commits.read(commit, name)
        if data is None or sha256_bytes(data) != expected:
            return None
        needed[name] = data
    return needed | _stored_objects(commits, commit)


def drop_unneeded_objects(wiki_dir: str | Path, names: Iterable[str]) -> None:
    """Remove stored objects that came back for one sync and that the wiki does not need any more."""
    root = _absolute_path(Path(wiki_dir))
    with storage_writer_lock(root):
        needed = _committed_inputs(root)[2]
        for name in names:
            if is_storage_path(name) and name not in needed and (data := _content(root / name)) is not None:
                unlink_guarded_bytes(root / name, expected=data)


__all__ = ["Automatic", "EARLIER_EDITS", "INDEX_FILES", "WikiCommits", "drop_unneeded_objects", "is_about", "is_same_text", "last_state_files", "lost_state_files", "state_files"]

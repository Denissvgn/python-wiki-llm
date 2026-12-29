"""Merges of two states of a wiki that no sync has combined yet.

Both branches have run a sync since they parted, and the merge keeps the index
of one of them. Until the next sync writes a new one, the wiki can have pages,
texts and confirmations that this index does not know. If only one branch has
run a sync, as for an ordinary pull request, there is nothing to combine.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
from functools import cached_property
import re
from typing import TYPE_CHECKING

from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME

if TYPE_CHECKING:
    from .wiki_commits import Commit, WikiCommits

_IN_PROGRESS = ("MERGE_HEAD", "REVERT_HEAD", "CHERRY_PICK_HEAD", "REBASE_HEAD")
_SQUASHED = re.compile(rb"^Squashed commit of the following:\n\ncommit ([0-9a-f]{40,64})$", re.MULTILINE)
_LATEST_COMMITS = 5_000  # Looked through for merges since the last sync.
_LATEST_ACTIONS = 200  # Looked through for rebases, and the commits of one that can belong together.
# What the log of Git says about a commit that it has copied.
_COPIED = re.compile(r"(?:(?:rebase|pull\b[^:]*\brebase|cherry-pick)\b(?![^:]*\((?:start|finish|abort)\))[^:]*|commit \(cherry-pick\)): ")
_LATEST_STASHES = 10
_TAKEN_STATES = 2  # So many commits in a row can each take the wiki of another branch. The search takes longer for each of them.
_SAMPLE = 200  # Files that have to show whether somebody has taken a branch over.


@dataclass(frozen=True)
class Merge:
    """Two branches that Git combines, or has combined."""

    ours: str
    theirs: str
    earlier: tuple[str, ...] = ()  # The commits from before both. There can be several, or none.
    result: str | None = None  # The commit with the merged files, if there is one.
    in_progress: bool = False
    options: tuple[str, ...] = ()  # What Git needs to do the same again.
    added: tuple[str, ...] = ()  # Commits with new files that belong to theirs. The stash keeps them on their own.
    steps: tuple[Merge, ...] = ()  # The commits that Git has copied one by one, as in a rebase. The latest one comes first.

    @property
    def sides(self) -> tuple[str, str]:
        return self.ours, self.theirs

    @property
    def base(self) -> str | None:
        return self.earlier[0] if self.earlier else None


@dataclass(frozen=True)
class Branch:
    """One of the branches that a sync has to combine."""

    commit: str
    # The commits from before this branch and those that come before it in the list. The first one has none.
    earlier: tuple[str, ...] = ()
    merge: Merge | None = None  # What has brought it.
    is_copied: bool = False  # Whether only its last change counts, as after a cherry-pick.

    @property
    def base(self) -> str | None:
        return self.earlier[0] if self.earlier else None


def open_operation(commits: WikiCommits) -> Merge | None:
    """Return what Git is combining at the moment, whatever the branches have done with the wiki."""
    head, directory = commits.head, commits.directory
    if head is None or directory is None:
        return None
    other_format = (directory / "reftable").is_dir()  # Most of these names have no file then.
    for name in _IN_PROGRESS:
        if not other_format and not (directory / name).is_file() or name == "REBASE_HEAD" and not commits.is_rebasing:
            continue
        commit = commits.resolve(name)
        if commit is None:
            continue
        if name == "MERGE_HEAD":
            return Merge(head, commit, commits.before(head, commit), in_progress=True)
        # Git takes over what one commit has changed, or takes it back. For a merge, only its user knows which side.
        parents = commits.parents(commit)
        if len(parents) != 1:
            return None
        theirs, earlier = (parents[0], commit) if name == "REVERT_HEAD" else (commit, parents[0])
        return Merge(head, theirs, (earlier,), in_progress=True, options=(f"--merge-base={earlier}",))
    # For these two, Git only leaves a trace that can also be older.
    try:
        squashed = _SQUASHED.search((directory / "SQUASH_MSG").read_bytes())
    except OSError:
        squashed = None
    candidates: list[Merge] = []
    if squashed is not None and (commit := commits.resolve(squashed[1].decode("ascii"))) is not None:
        candidates.append(Merge(head, commit, commits.before(head, commit), in_progress=True))
    stashes = (commits.output("log", "--walk-reflogs", f"--max-count={_LATEST_STASHES}", "--format=%H %P", "refs/stash", "--", missing=True) or b"").splitlines()
    # Without the tree of Git, each entry has to be compared with the files, and mostly the last one has come back.
    for kept, base, _, *new in (row.decode("ascii").split() for row in (stashes if stashes and commits.automatic_tree is not None else stashes[:1])):
        candidates.append(Merge(head, kept, (base,), in_progress=True, options=(f"--merge-base={base}",), added=tuple(new)))
    return next((merge for merge in candidates if _is_applied(commits, merge)), None)


def unfinished_merges(commits: WikiCommits) -> tuple[tuple[Merge, ...], tuple[Branch, ...]]:
    """Return the merges whose states no sync has combined yet, the latest one first, and their branches.

    Several merges can have followed each other. The branches are in the order
    in which a sync has to add them.
    """
    if commits.head is None:
        return (), ()
    found, state = _Search(commits).current(commits.head, commits.operation), commits.file(MANIFEST_FILENAME)
    # The state can also be an older one that a merge has taken from another branch.
    known = [commits.head, *([commits.operation.theirs] if commits.operation is not None else []), *commits_with_states(found.merges)]
    if not found.branches or commits.is_manifest(state) and not any(commits.has_state(commit) for commit in dict.fromkeys(known)):
        return (), ()  # A sync has run since then. A damaged state still waits for one.
    result: list[Branch] = [replace(found.branches[0], earlier=())]
    for branch in found.branches[1:]:
        branch = replace(branch, earlier=branch.earlier or commits.before(branch.commit, *(other.commit for other in result)))
        if not _is_taken_back(commits, result[0].commit, branch):
            result.append(branch)
    if len(result) < 2 or commits.is_shallow and not all(branch.earlier for branch in result[1:]):
        return (), ()  # In a shallow clone, their common commits can be missing.
    return found.merges, tuple(result)


def commits_with_states(merges: Iterable[Merge]) -> Iterator[str]:
    """Yield the commits from which the index can come after some merges. In several steps, it can also be one in between."""
    for merge in merges:
        yield from (*merge.sides, *(step.theirs for step in merge.steps))


def _is_taken_back(commits: WikiCommits, first: str, branch: Branch) -> bool:
    """Whether somebody has reverted the merge of a branch, so that nothing of it is left.

    If only the source is as before, the branch can still have texts about other classes. So a commit has to say that it has
    reverted the merge, or the wiki must have lost what the merge had brought.
    """
    if branch.base is None or branch.merge is None or (result := branch.merge.result) is None:
        return False
    ours, theirs = (commits.differences(branch.base, commit) for commit in (first, branch.commit))
    prefix, before = commits.prefix or "", commits.tree(branch.base)
    source = [path for path in sorted(theirs) if path not in ours and not path.startswith(prefix) and theirs[path] != before.get(path)][:_SAMPLE]
    merged = commits.tree(result) if source else {}
    if not any(merged.get(path) == theirs[path] for path in source) or not all(commits.has_file(path, before.get(path)) for path in source):
        return False
    # After a rebase of several commits, this is only the last one of them.
    if len(branch.merge.steps) < 2 and (commits.resolve("REVERT_HEAD") == result or commits.ids(
            "log", "--fixed-strings", f"--grep=This reverts commit {result}", "--max-count=1", "--format=%H", f"{result}..HEAD", "--")):
        return True
    names = [name for path in theirs if path.startswith(prefix) and (name := path[len(prefix):]) not in ("index.md", "log.md") and (
        name == DEFAULT_LAYOUT.governance or not name.startswith("."))]
    mine, brought = commits.files(first), commits.files(result)
    return not names or any(brought.get(name) != mine.get(name) for name in names) and all(commits.has_version(name, mine.get(name)) for name in names)


def _is_applied(commits: WikiCommits, merge: Merge) -> bool:
    """Whether somebody has taken over what only the other side has changed."""
    if merge.base is None:
        return False
    ours, theirs = (commits.differences(merge.base, side) for side in merge.sides)
    changed = [(path, identity) for path, identity in sorted(theirs.items()) if path not in ours]
    if changed and merge.in_progress and (merged := commits.automatic_tree) is not None:
        # Until the next commit, Git keeps what it has made of both sides, whatever somebody makes of the conflicts.
        return 2 * sum(merged.get(path) == identity for path, identity in changed) > len(changed)
    # Git keeps a stash after a conflict, so its new files can already be in the current commit.
    there = commits.tree(merge.ours) if merge.added else {}
    changed += (row for commit in merge.added for row in sorted(commits.tree(commit).items()) if there.get(row[0]) != row[1])
    # Somebody can have taken the whole wiki from one branch.
    changed = ([row for row in changed if not row[0].startswith(commits.prefix or "")] or changed)[:_SAMPLE]
    return 2 * sum(commits.has_file(path, identity) for path, identity in changed) > len(changed)


@dataclass(frozen=True)
class _Found:
    """What the history of a commit has: one state of the wiki, or several ones that nobody has combined yet."""

    state: str | None = None  # The commit that has brought the only state, if there is one.
    older: tuple[str, str] | None = None  # A commit with such an older state, and a later state that includes it.
    is_changed: bool = False  # Whether the wiki has changed since then.
    branches: tuple[Branch, ...] = ()  # There are at least two if there are several states.
    merges: tuple[Merge, ...] = ()  # What has brought them together, the latest one first.


class _Search:
    """Follow the history back to the last states that nobody has combined yet.

    The commits since the last state of the wiki are read at once. From the
    oldest one on, each of them has what its parents have, unless it brings a
    new state or something from another branch.
    """

    def __init__(self, commits: WikiCommits):
        self.commits = commits
        self._found: dict[str, _Found] = {}
        self._rows: dict[str, Commit] = {}
        self._places: dict[str, int] = {}  # Each commit that has been read has a number,
        self._before: dict[str, int] = {}  # and those before it are the bits of another one.
        self._waiting: set[str] = set()
        self._versions: dict[str, tuple[str | None, str | None]] = {}  # The manifest and the wiki of each commit.
        self._seen: dict[str | None, set[str]] = {}  # The manifests of all commits that have been decided, each with those that have brought it.
        self._copies: dict[str, Merge] = {}
        self._joined: dict[str, list[Merge]] = {}  # What a commit has brought although Git knows nothing about it.
        self._rebased: set[Merge] = set()
        self._older: dict[str, str | None] = {}
        self._looking_back = 0  # How many states the search has gone back behind the last one.

    def current(self, head: str, operation: Merge | None) -> _Found:
        """Return what the wiki has at the moment, also from an open merge."""
        found = self._with_changed_rebase(head, self.found(head))
        if operation is None:
            return found
        self._read_versions(commit for commit in (*operation.sides, *operation.earlier))
        if operation.options:
            return self._with_copy(operation, found) or found
        return self._join(operation, found, self.found(operation.theirs))

    def found(self, commit: str) -> _Found:
        """Return what the history of a commit has."""
        if commit not in self._found:
            last = self.commits.last_state(commit)
            if last is None or commit in self._waiting:
                return _Found(last)
            self._waiting.add(commit)
            self._read(commit, last)
            self._waiting.discard(commit)
        return self._found[commit]

    def _read(self, commit: str, last: str) -> None:
        since = [commit, *(f"^{parent}" for parent in self.commits.parents(last))]
        rows = [row for row in self.commits.history(f"--max-count={_LATEST_COMMITS}", *since, "--") if row.commit not in self._found]
        self._rows |= {row.commit: row for row in rows}
        for row in reversed(rows):
            before = self._bits(row.parents)
            self._places[row.commit], self._before[row.commit] = self._places.get(row.commit, len(self._places)), before
        self._read_versions(found for row in rows for found in (row.commit, *row.parents))
        self._find_copies(rows)
        for merge in _squashed(self.commits, since):
            self._joined.setdefault(merge.result or "", []).append(merge)
        for merge in self._rebases:
            if any(row.commit == merge.result for row in rows) and (new := self._without_known(merge)) is not None:
                self._joined.setdefault(merge.result or "", []).append(new)
                self._rebased.add(new)
        for row in reversed(rows):
            if row.commit not in self._found:
                self._found[row.commit] = self._decided(row, last)
                found = self._seen.setdefault(self._version(row.commit), set())
                if self._version(row.commit) not in map(self._version, row.parents):
                    found.add(row.commit)

    # What Git tells about many commits at once

    def _read_versions(self, commits: Iterable[str]) -> None:
        missing = [commit for commit in dict.fromkeys(commits) if commit not in self._versions]
        self._versions |= self.commits.versions_of_wiki(missing)

    def _version(self, commit: str) -> str | None:
        if commit not in self._versions:
            self._read_versions([commit])
        return self._versions[commit][0]

    @cached_property
    def _actions(self) -> list[tuple[str, str]]:
        """What Git has done last in this copy of the repository, the latest action first, each with the commit after it."""
        log = self.commits.output("log", "--walk-reflogs", f"--max-count={_LATEST_ACTIONS}", "--format=%H %gs", "HEAD", "--", missing=True) or b""
        return [(commit, action) for commit, _, action in (row.partition(" ") for row in log.decode("utf-8", "replace").splitlines())]

    @cached_property
    def _written(self) -> dict[str, bool]:
        """Tell for the latest commits whether somebody has written them here, or Git has copied them. The log has nothing about others."""
        found: dict[str, bool] = {}
        for (commit, action), (before, _) in reversed([*zip(self._actions, [*self._actions[1:], ("", "")])]):
            if commit in found:
                continue
            if action.startswith("commit: ") or _COPIED.match(action):
                found[commit] = action.startswith("commit: ")
            elif action.startswith("commit (amend): ") and before in found:
                found[commit] = found[before]
        return found

    @cached_property
    def _rebases(self) -> list[Merge]:
        """The branches of the last finished rebases, the latest one first. Only the log of this copy of the repository names them."""
        rows = self._actions
        found: list[Merge] = []
        finished: str | None = None
        amended: dict[str, str] = {}  # What somebody has made of a commit later.
        for (current, action), (before, _) in zip(rows, rows[1:]):
            if action.startswith("commit (amend): "):
                amended[before] = amended.get(current, current)
            elif re.search(r"\brebase\b[^:]*finish", action):
                finished = current
            elif re.search(r"\(start\): checkout ", action):
                # Otherwise, somebody has given it up, or the branch has only moved forward.
                if finished is not None and finished != current:
                    found += (Merge(current, before, result=result) for result in dict.fromkeys((finished, amended.get(finished, finished))))
                finished = None
        return found

    def _without_known(self, merge: Merge) -> Merge | None:
        """Leave out what the new base of a rebased branch has already, for example after a pull request with the same commits. Git has skipped them.

        Return nothing if the branch has brought nothing else for the wiki.
        """
        earlier = self.commits.before(*merge.sides)
        ours, theirs = (self.commits.history(f"--max-count={_LATEST_COMMITS}", side, *(f"^{commit}" for commit in earlier), "--") for side in merge.sides)
        self._read_versions((*earlier, *(commit for row in (*ours, *theirs) for commit in (row.commit, *row.parents))))
        # The base has a copy of such a commit, or it has had the same wiki or state, as after a squash.
        copied = {(row.author, row.title) for row in ours if row.committed > row.authored}
        wikis = {self._versions[row.commit][1] for row in ours} - {*(self._versions[commit][1] for commit in earlier), None}
        # A picked commit also brings its state, but nothing of what its branch has written before.
        states = {self._version(row.commit) for row in ours if row.committed == row.authored} - {*map(self._version, earlier), None}
        changed = [row for row in theirs if any(self._versions[row.commit][1] != self._versions[parent][1] for parent in row.parents)]
        for number, row in enumerate(changed):
            state, wiki = self._versions[row.commit]
            # Somebody can have written texts after the last sync. They are new, although the state is known.
            is_known = wiki in wikis or row.committed == row.authored and state in states - {self._version(row.parents[0])}
            if is_known or all((other.author, other.title) in copied for other in changed[number:]):
                return replace(merge, earlier=(row.commit,), options=(f"--merge-base={row.commit}",)) if number else None
        return merge

    def _find_copies(self, rows: Sequence[Commit]) -> None:
        """Find what somebody has picked from other branches, or has rebased.

        A copy has the author and the time of the original commit, and only its
        own time is later. If a program has made both within one second, each
        of them looks like a copy of the other one, and only the log can tell.
        """
        known = {step.theirs for step in self._copies.values()}
        copies: dict[str, list[Commit]] = {}
        titled: dict[tuple[str, str], list[Commit]] = {}
        for row in rows:
            if len(row.parents) == 1 and row.commit not in known:
                copies.setdefault(row.author, []).append(row)
                titled.setdefault((row.author, row.title), []).append(row)
        if not copies:
            return
        first = min(row.authored for found in copies.values() for row in found)
        found: dict[str, list[Commit]] = {}
        forms: list[tuple[Commit, Commit]] = []
        for row in self.commits.history("--no-merges", f"--since=@{first} +0000", "--", everywhere=True):
            if len(row.parents) != 1 or row.commit in self._copies:
                continue
            group, before = copies.get(row.author, []), self._bits(row.parents)
            for copy in group if len(group) <= _SAMPLE else titled.get((row.author, row.title), []):
                if row.commit == copy.commit or row.committed > copy.committed:
                    continue
                if row.committed == copy.committed and self._written.get(copy.commit) and not self._written.get(row.commit):
                    continue
                if row.parents == copy.parents:
                    forms.append((copy, row))  # Somebody has amended it.
                elif not (before >> self._places[copy.commit] & 1 or self._bits(copy.parents) >> self._places.get(row.commit, len(self._places)) & 1):
                    # What comes before or after a commit is no version of it.
                    found.setdefault(copy.commit, []).append(row)
        self._read_versions(commit for originals in (*found.values(), [row for _, row in forms]) for row in originals for commit in (row.commit, *row.parents))
        # If a commit has had the same state before somebody has amended it, it is no copy of one from somewhere else.
        same = {copy.commit for copy, row in forms if row.committed == row.authored and self._written.get(row.commit, True)
                and self._version(row.commit) == self._version(copy.commit)}
        for copy in (row for group in copies.values() for row in group if row.commit in found and row.commit not in same):
            row = self._original(copy, [row for row in found[copy.commit] if (other := self._copies.get(row.commit)) is None or other.theirs != copy.commit])
            if row is not None:
                self._rows[row.commit] = row
                self._copies[copy.commit] = _copy(copy, row)

    def _original(self, copy: Commit, rows: list[Commit]) -> Commit | None:
        """Choose the commit that somebody has picked or rebased.

        There can be several ones that look alike. Somebody can have amended or
        rebased it before, or other branches have a copy as well.
        """
        def has_state(row: Commit) -> bool:
            return self._version(row.commit) != self._version(row.parents[0])

        rows = [row for row in rows if row.title == copy.title] or rows
        if len({row.parents for row in rows}) > 1:
            message = self.commits.output("log", "--max-count=1", "--format=%B", copy.commit, "--") or b""
            named = re.findall(rb"^\(cherry picked from commit ([0-9a-f]{40,64})\)$", message, re.MULTILINE)
            if exact := [row for row in rows if named and row.commit == named[-1].decode("ascii")]:
                return exact[0]
        if has_state(copy):  # It can have the wiki of the original.
            rows = [row for row in rows if self._version(row.commit) == self._version(copy.commit)] or rows
        # If the original had started from the same state, Git would have taken its wiki without a question.
        rows = [row for row in rows if not has_state(row) or self._version(row.parents[0]) != self._version(copy.parents[0])] or rows
        rows = sorted(rows, key=lambda row: (row.committed, row.commit))
        states = [row for row in rows if has_state(row)]
        if not states or rows[-1] in states or states[-1].parents == rows[-1].parents:
            return rows[-1] if rows else None
        # The latest one has no texts. It can be a copy as well that has kept the wiki of another branch.
        return self._original(rows[-1], rows[:-1])

    def _bits(self, parents: Iterable[str]) -> int:
        """Return some commits with everything before them, as far as it has been read. Each commit is one bit."""
        found = 0
        for parent in parents:
            if parent in self._places:
                found |= self._before[parent] | 1 << self._places[parent]
        return found

    # Decisions about one commit

    def _decided(self, row: Commit, last: str) -> _Found:
        joined, step, is_merge = self._joined.get(row.commit, []), self._copies.get(row.commit), len(row.parents) > 1
        version, before = self._version(row.commit), {self._version(parent) for parent in row.parents}
        is_changed, is_new = version is not None and version not in before, False
        if step is not None and not (any(
                self._versions[commit][1] != self._versions[parent][1] for commit, parent in ((row.commit, step.ours), (step.theirs, step.earlier[0]))) and self._is_copy(step)):
            step = None  # It has nothing to do with the wiki, or two commits of one person only have the same time.
        if is_changed:
            sides = {commit for merge in (*joined, *([step] if step is not None else [])) for commit in merge.sides}
            is_new = version not in map(self._version, sides) and not ((joined or step is not None or is_merge) and self._is_damaged(row.commit))
        if is_new and row.commit == last and not self._can_take_a_branch(row):
            return _Found(row.commit, is_changed=True)
        parents = [self.found(parent) if row.commit == last else self._found.get(parent) or _Found(older=(parent, last)) for parent in row.parents]
        # Somebody can have taken the wiki from one of several branches after their merge.
        others = {self._version(branch.commit) for parent in parents for branch in parent.branches}
        # A copy of this commit can have been there before.
        is_known = version in others or version in self._seen and not any(
            (copy := self._copies.get(commit)) is not None and copy.theirs == row.commit for commit in self._seen[version])
        if not parents or is_new and not (others and is_known):
            return _Found(row.commit if version is not None else None, is_changed=True)
        found = self._with_copy(step, parents[0]) if step is not None else None
        if found is None:
            found = parents[0]
            for parent, other in zip(row.parents[1:], parents[1:]):
                found = self._join(Merge(row.parents[0], parent, result=row.commit), found, other)
            if is_changed and step is not None and not found.branches:
                found = _Found(row.commit)  # Git has only taken the state of this branch forward.
            if self._versions[row.commit][1] not in {self._versions[parent][1] for parent in row.parents}:
                found = replace(found, is_changed=True)
        for merge in joined:
            ours = found if merge.ours == row.commit else self.found(merge.ours)
            whole = self._join(merge, ours, self.found(merge.theirs))
            if whole.merges and whole.merges[0].sides == merge.sides and merge in self._rebased:
                whole = self._with_steps(whole) or found
            found = whole
        return found

    def _can_take_a_branch(self, row: Commit) -> bool:
        """Whether a commit has only changed the wiki. Then it can have the one of a branch that somebody has squashed or picked before."""
        if self._looking_back >= _TAKEN_STATES or len(row.parents) != 1 or any(
                not path.startswith(self.commits.prefix or "") for path in self.commits.differences(row.parents[0], row.commit)):
            return False
        self._looking_back += 1  # Without a limit, this would go on through all states.
        self.found(row.parents[0])
        self._looking_back -= 1
        return True

    def _is_synced(self, commit: str, sources: Iterable[str]) -> bool:
        """Whether somebody has run a sync before the result of a merge has become a commit, instead of taking a state from its ``sources``."""
        return self._version(commit) not in map(self._version, sources) and not self._is_damaged(commit)

    def _is_damaged(self, commit: str) -> bool:
        """Whether Git has mixed the manifests of two branches."""
        data = self.commits.read(commit, MANIFEST_FILENAME)
        return data is not None and not self.commits.is_manifest(data)

    def _state(self, found: _Found) -> str | None:
        if found.state is not None or found.older is None:
            return found.state
        commit = found.older[0]
        if commit not in self._older:
            self._older[commit] = self.commits.last_state(commit)
        return self._older[commit]

    def _join(self, merge: Merge, ours: _Found, theirs: _Found) -> _Found:
        """Put together what two branches have."""
        if not ours.branches and not theirs.branches:
            latest = self._latest(ours, theirs)
            if latest is not None:
                return replace(latest, is_changed=ours.is_changed or theirs.is_changed)
        elif not theirs.branches and not theirs.is_changed or not ours.branches and not ours.is_changed:
            return ours if ours.branches else theirs  # The other one has nothing of its own for the wiki.
        first, second = ([*(found.branches or (Branch(commit),))] for found, commit in zip((ours, theirs), merge.sides))
        # Another branch can have started from one of them. It has everything then.
        independent = self.commits.independent(branch.commit for branch in (*first, *second) if not branch.is_copied)

        def counts(branch: Branch) -> bool:
            # A picked commit brings nothing if its original is in the history of another branch, which can have changed its texts since then.
            return branch.commit in independent if not branch.is_copied else not any(
                self.commits.before(branch.commit, other) == (branch.commit,) for other in independent)

        kept, new = ([branch for branch in branches if counts(branch)] for branches in (first, second))
        new = [branch for branch in new if branch.commit not in [other.commit for other in kept]]
        if not new or not kept:
            return ours if kept else theirs
        if not any(branch.is_copied for branch in (*kept, *new)):
            states = {self._version(state): state for branch in (*kept, *new) if (state := self._state(self.found(branch.commit))) is not None}
            if len(latest := self.commits.independent(states.values())) < 2:
                return _Found(next(iter(latest), None), is_changed=True)
        merge = replace(merge, earlier=merge.earlier or self.commits.before(*merge.sides))
        # If Git has asked about a text, it has compared it with this commit.
        earlier = merge.earlier if len(kept) == len(first) and len(second) == 1 else ()
        new = [replace(branch, merge=branch.merge or merge, earlier=branch.earlier or earlier) for branch in new]
        return _Found(is_changed=True, branches=(*kept, *new), merges=(merge, *dict.fromkeys((*ours.merges, *theirs.merges))))

    def _latest(self, ours: _Found, theirs: _Found) -> _Found | None:
        """Return which of two states includes the other one, unless each branch has one of its own."""
        for one, other in ((ours, theirs), (theirs, ours)):
            if one.older is not None and (other.older[1] if other.older is not None else other.state) == one.older[1]:
                return other  # The same later state includes both, or one has come after the other.
        states = [self._state(found) for found in (ours, theirs)]
        if None in states or states[0] == states[1] or self._version(states[0] or "") == self._version(states[1] or ""):
            return ours if states[0] is not None else theirs
        latest = self.commits.independent(state for state in states if state is not None)
        return (ours if states[0] in latest else theirs) if len(latest) == 1 else None

    # Commits that Git has copied

    def _with_copy(self, step: Merge, before: _Found) -> _Found | None:
        """Add what a copied commit has brought, together with those that Git has copied right before it. Return nothing if it is no state."""
        steps = [step]
        while len(steps) < _LATEST_ACTIONS and (earlier := self._copies.get(steps[-1].ours)) is not None and (
                earlier.theirs == steps[-1].base and not self._is_synced(earlier.result or "", earlier.sides)):
            steps.append(earlier)
        first = steps[-1]
        ours = before if len(steps) == 1 else self.found(first.ours)
        versions = [self._version(commit) for commit in (first.ours, step.theirs, *first.earlier)]
        if None in versions or versions[1] == versions[2] or not ours.branches and versions[0] in versions[1:]:
            return None
        merge = replace(step, ours=first.ours, earlier=first.earlier, options=first.options, steps=tuple(steps)) if len(steps) > 1 else step
        return _Found(is_changed=True, branches=(*(ours.branches or (Branch(first.ours),)), Branch(step.theirs, merge.earlier, merge, True)),
                      merges=(merge, *ours.merges))

    def _is_copy(self, step: Merge) -> bool:
        """Whether a commit has the same change as another one with the same author and time. Several people can use one name."""
        copy, original = self._rows[step.result or ""], self._rows[step.theirs]
        is_later, has_title = copy.committed > copy.authored, copy.title == original.title
        if has_title and (is_later or self._written.get(copy.commit) is False):
            return True
        if not is_later and not has_title:
            return False
        # Somebody can have changed the message, or a program has made both within one second. The wiki of a copy can come
        # from either branch, so it only counts if there is nothing else. Every sync changes the index.
        prefix = self.commits.prefix or ""
        changes = [{(path, identity is None) for path, identity in self.commits.differences(first, second).items() if "/.llm-wiki-" not in f"/{path}"}
                   for first, second in ((step.ours, copy.commit), (original.parents[0], step.theirs))]
        source = [{row for row in rows if not row[0].startswith(prefix)} for rows in changes] if prefix else [set[tuple[str, bool]]() for _ in changes]
        ours, theirs = source if source[0] else changes
        return bool(ours) and ours <= theirs

    def _with_steps(self, found: _Found) -> _Found | None:
        """Add the single commits that a rebase has copied. Return nothing if a sync has run in between, because it has combined some of them."""
        merge = found.merges[0]
        copied = self.commits.history(f"--max-count={_LATEST_ACTIONS}", merge.result or "", f"^{merge.ours}", "--")
        originals = [row for row in self.commits.history(
            f"--max-count={_LATEST_ACTIONS}", merge.theirs, *(f"^{commit}" for commit in merge.earlier), "--") if len(row.parents) == 1]
        self._read_versions(row.commit for row in (*copied, *originals))
        if any(self._is_synced(row.commit, (*merge.sides, *(row.commit for row in originals))) for row in copied):
            return None
        steps = tuple(_copy(row, original) for row, original in _pairs([row for row in copied if len(row.parents) == 1], originals))
        whole = replace(merge, steps=steps)
        return replace(found, merges=(whole, *found.merges[1:]), branches=tuple(
            replace(branch, merge=whole) if branch.merge == merge else branch for branch in found.branches))

    def _with_changed_rebase(self, head: str, found: _Found) -> _Found:
        """Add a rebased branch if somebody has changed its last commit since then, or has put all of them together."""
        self._read_versions(commit for merge in self._rebases for commit in merge.sides)
        for merge in self._rebases:
            ours, theirs = map(self._version, merge.sides)
            if merge.result == head or ours == theirs or self._version(head) not in (ours, theirs) or not all(
                    branch.is_copied or branch.commit == merge.ours for branch in found.branches):
                continue
            if self.commits.before(merge.result or "", head) == (merge.result,) or self.commits.before(merge.ours, head) != (merge.ours,):
                continue
            if (new := self._without_known(merge)) is None:
                continue
            merge = replace(new, earlier=new.earlier or self.commits.before(*merge.sides), result=head)
            whole = self._join(merge, self.found(merge.ours), self.found(merge.theirs))
            if whole.merges and whole.merges[0].sides == merge.sides and _is_applied(self.commits, merge):
                return self._with_steps(whole) or found
        return found


def _pairs(copied: Iterable[Commit], originals: Sequence[Commit]) -> Iterator[tuple[Commit, Commit]]:
    """Yield the commits of a rebased branch with their originals. Both have the same order.

    A program can make several commits within one second, also with the same
    title. Somebody can have changed the title of a commit.
    """
    waiting = [*originals]
    for copy in copied:
        found = [row for row in waiting if row.author == copy.author and row.title == copy.title] or [row for row in waiting if row.author == copy.author]
        if found:
            waiting.remove(found[0])
            yield copy, found[0]


def _copy(copy: Commit, original: Commit) -> Merge:
    """Return what Git has combined to copy a commit."""
    return Merge(copy.parents[0], original.commit, original.parents, copy.commit, options=(f"--merge-base={original.parents[0]}",))


def _squashed(commits: WikiCommits, since: Sequence[str]) -> Iterator[Merge]:
    """Yield the squashed branches, if somebody has kept the message of Git."""
    messages = commits.output("log", "--no-merges", "--basic-regexp", "--grep=^Squashed commit of the following:", f"--max-count={_LATEST_ACTIONS}",
                              "--format=%H%n%B%x00", *since, "--") or b""
    for message in messages.split(b"\0"):
        result, _, body = message.strip().partition(b"\n")
        squashed = _SQUASHED.search(body)
        if squashed is not None and (theirs := commits.resolve(squashed[1].decode("ascii"))) is not None and (
                parents := commits.parents(result.decode("ascii"))):
            yield Merge(parents[0], theirs, result=result.decode("ascii"))


__all__ = ["Branch", "Merge", "commits_with_states", "open_operation", "unfinished_merges"]

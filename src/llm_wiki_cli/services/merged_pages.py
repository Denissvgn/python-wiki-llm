"""The files of a wiki as all sides of its merges have them.

Git merges a page line by line, and it looks for renamed files by their
similarity. So it can put a text on the page of another class, or remove a page
that the merged source still needs. Somebody can also have taken all conflicted
files, or the whole wiki, from one side. The commits still have all complete
versions. This module lays them out side by side, and a sync then gives each
text to its class or file. What a person has edited since the merge stays, and
the texts of a side that has not reached the edited page come to it.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass, field
from functools import cached_property
from itertools import count
from pathlib import Path
import re

from llm_wiki_engine.source_selection import SourceSelectionError, SourceSelectionPolicy, path_is_selected
from llm_wiki_engine.sync_manifest import ManifestPageSource, SyncManifest
from llm_wiki_engine.validation import portable_path_key

from .bootstrap_runtime import shown_semantics
from .described_pages import FORMER, TABLES, Declaration, declaration, page_declaration, page_scope, page_text, recorded_texts
from .merge_conflicts import (
    WHOLE_PAGE, Key, Versions, has_open_conflict, has_own_line, has_text, known_texts, own_texts, versions,
)
from .page_custody import are_unrelated, continued_definitions
from .unfinished_merges import Branch, Merge
from .wiki_commits import Edit, WikiCommits, is_same_text

FOLDERS = ("entities/", "modules/")
_NUMBERED = re.compile(r"(.+)_[0-9]+\.md")  # The names of files that ``lay_out_pages`` writes aside.
_LINK = re.compile(r"\]\((?:\.\./(entities|modules)/)?([^/()\s]+\.md)\)")


class Source:
    """The source files in the work tree, and which of them a sync reads."""

    def __init__(self, root: Path, selection: SourceSelectionPolicy | None = None):
        self.root, self.selection = root, selection
        self._defined: dict[Declaration, int] = {}

    def definitions(self, found: Declaration) -> int:
        """Count how often a file seems to define a class. A sync decides about that later."""
        if found not in self._defined:
            self._defined[found] = _definitions(self.root, found)
        return self._defined[found]

    def has_function(self, file: str, symbol: str) -> bool:
        """Whether a file certainly defines a function, or the class and the method in ``Class.method``. Most languages have a word for it."""
        path, (owner, _, name) = self.root / file, symbol.rpartition(".")
        if not path.is_file() or owner and not self.definitions((file, owner.rpartition(".")[2])):
            return False
        return re.search(
            rf"(?m)^(?!\s*(?:#|//|/?\*|--)).*?(?:\b(?:def|function\*?|func|fn)\s+(?:\([^()\n]*\)\s*)?{re.escape(name)}\b"
            rf"|\b(?:const|let|var)\s+{re.escape(name)}\s*=)", path.read_text(encoding="utf-8", errors="replace")) is not None

    def is_selected(self, found: Declaration) -> bool:
        try:
            return self.selection is None or path_is_selected(self.selection, found[0])
        except SourceSelectionError:
            return True  # Somebody has written something else there.

    def can_continue(self, earlier: ManifestPageSource, owner: ManifestPageSource) -> bool:
        """Whether one class or file can be what another one was before.

        One that is still at its place has not moved, although the selection
        can leave out its file now.
        """
        found = declaration(earlier)
        return found == declaration(owner) or self.is_selected(found) or not self.definitions(found)


@dataclass(frozen=True)
class Origin:
    """The page that a file of the wiki has, as a commit has recorded it."""

    commit: str
    page: str
    base: str | None  # The commit from before the side and those that come first.
    order: int = 0  # When a sync has to add the side.
    others: tuple[tuple[str, str], ...] = ()  # The commits of the other sides with their names of the same page.


@dataclass(frozen=True)
class Dropped:
    """Texts that are not in the wiki any more, because somebody has chosen another version."""

    path: str
    parts: tuple[str, ...]
    commit: str  # It still has them.
    page: str  # The name there.
    source: str | None = None  # The file of its function, if this is a flow or workflow page. Such a page can get another name.


@dataclass
class Layout:
    """What a wiki needs so that it has the versions of all sides."""

    contents: dict[str, bytes] = field(default_factory=dict)
    origins: dict[str, Origin] = field(default_factory=dict)
    aside: set[str] = field(default_factory=set)  # New files for the version of a side that has no other place.
    # Files that go: another page needs the name, their source is left out now, or Git has left them under a name that nothing has.
    removed: set[str] = field(default_factory=set)
    leaving: frozenset[str] = frozenset()  # All files whose source is left out now. The sync itself removes those of the index.
    renamed: set[str] = field(default_factory=set)  # Files whose page has another name in the index and gets a new content under that one, or goes.
    # Files with a page that a person has created, whatever the index says. If only this sync has brought one back, with the commits that have it.
    of_persons: dict[str, tuple[Dropped, ...]] = field(default_factory=dict)
    given_way: set[str] = field(default_factory=set)  # Those that go again, because a class or module needs their names.
    # What a page has been after the merges, the latest one first, by the files with its versions. It shows what somebody has decided.
    chosen: dict[str, tuple[str, ...]] = field(default_factory=dict)
    dropped: list[Dropped] = field(default_factory=list)
    kept: list[tuple[str, str]] = field(default_factory=list)  # Files with pages that stay as history, each with the reason.
    names: dict[str, str] = field(default_factory=dict)  # Pages that have no file, with the name of the same page on another side.
    # Flow and workflow pages that only the index of another branch names, each with the file of its function.
    surfaces: dict[str, str] = field(default_factory=dict)
    texts: list[Dropped] = field(default_factory=list)  # What the branches have written on such pages.
    source: Source | None = None

    @property
    def keys_of_persons(self) -> frozenset[str]:
        return frozenset(map(portable_path_key, self.of_persons))

    def without_other_pages(self, paths: Iterable[str], commits: WikiCommits) -> tuple[str, ...]:
        """Return the files that still have the page that the index names, and not one of a person or of another side."""
        places: dict[str, list[str]] = {}
        for place in self.origins:
            places.setdefault(portable_path_key(place), []).append(place)
        return tuple(path for path in paths if (key := portable_path_key(path)) not in self.keys_of_persons and not any(
            place == path or commits.is_one_file(place, path) for place in places.get(key, ())))

    def give_way(self, needed: Set[str]) -> None:
        """Let the pages of persons go that only this sync has brought back, if a class or module needs their names.

        For others, a sync stops until somebody has moved them. Nobody can move a file that is not there.
        """
        for path, rows in [*self.of_persons.items()]:
            if rows and portable_path_key(path) in needed:
                del self.of_persons[path]
                self.given_way.add(path)
                self.dropped += rows


@dataclass(frozen=True, eq=False)
class Version:
    """The page of a class or module as one side has it."""

    path: str
    side: int
    declaration: Declaration
    data: bytes = field(repr=False)
    state: SyncManifest = field(repr=False)

    @property
    def key(self) -> tuple[int, str]:
        return self.side, self.path

    @property
    def text(self) -> str:
        return page_text(self.data)

    @property
    def headings(self) -> tuple[str, ...]:
        return TABLES[page_scope(self.path)]

    def generated(self) -> list[Mapping]:
        """Return the texts that the last sync of this side has written on the page."""
        owner = self.state.page_source_mappings.get(self.path)
        texts = shown_semantics(recorded_texts(self.state, owner)) if owner is not None else None
        return [texts] if texts else []

    def has_own_text(self, others: Iterable[bytes] = ()) -> bool:
        """Whether a person has written something on this page that none of the other ones has."""
        known = [own_texts(page_text(data), self.headings, {}) for data in others]
        return any(text not in [texts.get(key) for texts in known] for key, text in self.own_texts().items())

    def own_texts(self) -> dict[Key, str]:
        """Return what a person has written on this page."""
        return own_texts(self.text, self.headings, known_texts(self.generated()))

    def number(self) -> int:
        """Return how many pages the branch has for this class. A file can define it several times."""
        return max(1, sum(declaration(owner) == self.declaration and path not in self.state.tombstones
                          for path, owner in self.state.page_source_mappings.items()))


@dataclass(frozen=True, eq=False)
class Page:
    """The page of one class or module on all sides that have it, in the order in which a sync adds them."""

    versions: tuple[Version, ...]
    # The version from before each side and those that come first, with its commit. A page that is new there has none.
    earlier: Mapping[int, tuple[str, bytes]] = field(repr=False)

    def others(self, version: Version) -> list[Version]:
        return [other for other in self.versions if other.side != version.side]

    def before(self, version: Version) -> list[bytes]:
        """Return the page from before a side. The first side has a base with each of the other ones."""
        return [self.earlier[version.side][1]] if version.side in self.earlier else [] if version.side else [data for _, data in self.earlier.values()]

    def is_changed(self, version: Version) -> bool:
        """Whether a side has changed the page."""
        return not any(is_same_text(version.data, data) for data in self.before(version))

    def written(self, version: Version) -> dict[Key, tuple[str, str]]:
        """Return what people of only this side have written, each text with the one from before."""
        before = [own_texts(page_text(data), version.headings, {}) for data in self.before(version)]
        others = [other.own_texts() for other in self.others(version)]
        return {key: (text, next((texts[key] for texts in before if key in texts), "")) for key, text in version.own_texts().items()
                if text not in [texts.get(key) for texts in (*before, *others)]}

    def has_dropped(self, version: Version) -> bool:
        """Whether a side has removed what a person had written on the page before."""
        known = known_texts([texts for item in self.versions for texts in item.generated()])
        here = own_texts(version.text, version.headings, known)
        return any(own_texts(page_text(data), version.headings, known).keys() - here.keys() for data in self.before(version))

    def has_more(self, now: bytes, version: Version) -> bool:
        """Whether a file has a text of a person that is new and that one of the versions lacks."""
        known = known_texts(texts for item in self.versions for texts in item.generated())
        others = [own_texts(page_text(data), version.headings, known) for data in (version.data, *(data for _, data in self.earlier.values()))]
        return any(text not in [texts.get(key) for texts in others] for key, text in own_texts(page_text(now), version.headings, known).items())

    def is_merged(self, now: bytes) -> bool:
        """Whether a file has the changes of all sides, and nothing of another page."""
        if has_open_conflict(page_text(now)):
            return False
        taken = [is_same_text(now, version.data) for version in self.versions]
        if any(taken) and any(self.is_changed(version) for version, is_taken in zip(self.versions, taken) if not is_taken):
            return False  # The page comes from one side. Its lines do not show whether another one has given them another order.
        found = _lines(now)
        wanted, known, added, removed = frozenset[str](), frozenset[str](), frozenset[str](), frozenset[str]()
        for version in self.versions:
            lines, before = _lines(version.data), next(map(_lines, self.before(version)), frozenset[str]())
            wanted = (wanted - (before - lines)) | (lines - before) if known else lines
            known |= lines
            if before:
                added, removed = added | (lines - before), removed | (before - lines)
        return wanted <= found <= known and not found & (removed - added)

    def texts(self) -> Versions:
        """Return the first and the last version of the page with the one from before."""
        first, last = self.versions[0], self.versions[-1]
        before = self.earlier.get(last.side)
        return Versions(first.text, last.text, page_text(before[1]) if before is not None else None)


class Side:
    """The pages of one side."""

    def __init__(self, commits: WikiCommits, branch: Branch, number: int, source: Source | None = None):
        self.commits, self.branch, self.number, self.source = commits, branch, number, source
        self.commit = branch.commit
        self.tree = commits.recorded_pages(self.commit)
        self.state = commits.manifest(self.commit)
        self.earlier_trees = [commits.recorded_pages(commit) for commit in branch.earlier]
        self._versions: dict[str, Version | None] = {}
        self._later: dict[str, dict[str, str]] = {}

    def has_page_of_person(self, path: str) -> bool:
        """Whether a person has created a page where a sync puts those of classes and modules, or has replaced all text of a former one."""
        if path not in self.tree or not path.startswith(FOLDERS) or (
                self.state is not None and path in self.state.page_source_mappings and path not in self.state.tombstones):
            return False
        data = self.commits.read_page(self.commit, path)
        return data is not None and page_declaration(path, data) is None

    def version(self, path: str) -> Version | None:
        """Return the page of a class or module that this side has recorded with this name."""
        if path not in self._versions:
            state, data = self.state, None
            if state is not None and path in state.page_source_mappings and path in self.tree:
                data = self.commits.read_page(self.commit, path)
            named = page_declaration(path, data) if data is not None else None
            self._versions[path] = Version(path, self.number, named, data, state) if state is not None and data is not None and named is not None else None
        return self._versions[path]

    def name_before(self, path: str, base: str) -> str | None:
        """Return the name that a page had in an earlier commit, unless it is new."""
        state, before = self.state, self.commits.manifest(base)
        owner = state.page_source_mappings.get(path) if state is not None else None
        name = page_before(path, state, owner, before) if state is not None and owner is not None and before is not None else None
        if name is None or state is None or owner is None or before is None:
            return None
        earlier = before.page_source_mappings[name]
        # This side can have left out the file, and then another class has got the name of the page.
        is_unread = earlier.source_path not in state.sources and declaration(earlier) != declaration(owner)
        return name if self.source is None or self.source.can_continue(earlier, owner) and not (
            is_unread and self.source.definitions(declaration(earlier))) else None

    def version_since(self, name: str, base: str) -> Version | None:
        """Return what has become of a page of an earlier commit."""
        if base not in self._later:
            self._later[base] = {before: path for path in (self.state.page_source_mappings if self.state is not None else ())
                                 if (before := self.name_before(path, base)) is not None}
        path = self._later[base].get(name)
        return self.version(path) if path is not None else None


class Sides:
    """The pages of all branches that a sync has to combine."""

    def __init__(self, commits: WikiCommits, branches: Iterable[Branch], merges: Iterable[Merge], source: Source | None = None):
        self.commits, self.merges = commits, [*merges]
        self.all = [Side(commits, branch, number, source) for number, branch in enumerate(branches)]
        self._pages: dict[tuple[int, str], Page] = {}
        self._earlier: dict[tuple[str, str], bytes | None] = {}
        # The side whose index is in the wiki knows its own pages best.
        self.kept = next((side for side in self.all if commits.has_state(side.commit)), self.all[0])
        tips = {side.commit for side in self.all}
        # The commits after each merge, and right before the next one. They show what somebody has decided, the latest one first.
        self.decided = [*dict.fromkeys(commit for merge in self.merges for commit in (merge.result, *merge.sides) if commit is not None and commit not in tips)]
        trees = {commit: commits.pages(commit) for commit in (*(commit for side in self.all for commit in (side.commit, *side.branch.earlier)), *self.decided)}
        commits.prepare((commit, path) for commit, tree in trees.items() for path, blob in tree.items() if any(other.get(path) != blob for other in trees.values()))
        commits.find_recorded(FOLDERS, {path for side in self.all for path in side.tree if path.startswith(FOLDERS)})

    @property
    def in_order(self) -> list[Side]:
        return [self.kept, *(side for side in self.all if side is not self.kept)]

    def states(self) -> list[SyncManifest]:
        """Return the states of all sides, and those from before."""
        commits = dict.fromkeys((*(side.commit for side in self.all), *(commit for side in self.all for commit in side.branch.earlier)))
        return [state for commit in commits if (state := self.commits.manifest(commit)) is not None]

    def at(self, path: str) -> list[Page]:
        """Return the pages that have this name on any side, first the one of the kept side."""
        found: list[Page] = []
        for side in self.in_order:
            if (version := side.version(path)) is not None and (page := self.page(version)) not in found:
                found.append(page)
        return found

    def page(self, version: Version) -> Page:
        """Find the same page on all other sides. It can have another name there."""
        if version.key not in self._pages:
            page = self._linked(version)
            self._pages |= {member.key: page for member in page.versions}
        return self._pages[version.key]

    def _linked(self, version: Version) -> Page:
        found, earlier, waiting = {version.side: version}, {}, [version]
        while waiting:
            current = waiting.pop()
            for side in self.all[1:]:  # Its base also belongs to the sides before it.
                if current.side > side.number:
                    continue
                before = self._before(current, side)
                if before is None:
                    continue
                if side.number not in earlier or current.side == side.number:
                    earlier[side.number] = before[0], before[2]
                for other in self.all[:side.number + 1]:
                    if other.number not in found and (linked := other.version_since(before[1], before[0])) is not None:
                        found[other.number] = linked
                        waiting.append(linked)
        for side in self.all:
            # Several sides can have added the same class.
            other = side.version(version.path) if side.number not in found and not earlier else None
            if other is not None and other.declaration == version.declaration and not any(
                    self._before(other, later) for later in self.all[max(1, side.number):]):
                found[side.number] = other
        versions = tuple(found[number] for number in sorted(found))
        return Page(versions, {number: before for number, before in earlier.items() if number in found})

    def _before(self, version: Version, side: Side) -> tuple[str, str, bytes] | None:
        """Return a page as it was before a side and those that come first: the commit, its name and its content."""
        found = []
        for base in side.branch.earlier:
            name = self.all[version.side].name_before(version.path, base)
            if name is not None and (base, name) not in self._earlier:
                self._earlier[base, name] = self.commits.read_page(base, name)
            if name is not None and (data := self._earlier[base, name]) is not None:
                found.append((base, name, data))
        # Branches that have merged each other have several common commits. One of the sides can still have the page as in one of them.
        return next((row for row in found if any(
            (other := self.all[number].version_since(row[1], row[0])) is not None and is_same_text(other.data, row[2])
            for number in range(side.number + 1))), next(iter(found), None))

    @cached_property
    def _own_files(self) -> tuple[list[str], ...]:
        """The files that only one of the sides has brought, for each side."""
        def is_new(path: str, side: Side) -> bool:
            others = (other for other in self.all if other is not side)
            return not any(path in tree for other in others for tree in (other.tree, *other.earlier_trees)) and not any(path in tree for tree in side.earlier_trees)

        return tuple([path for path in side.tree if is_new(path, side)] for side in self.all)

    @cached_property
    def _has_own_files(self) -> tuple[bool, ...]:
        """Whether the wiki has any of these files. Otherwise, somebody has taken the whole wiki from another side."""
        return tuple(any(self.commits.file(path) is not None for path in files) for files in self._own_files)

    def is_dropped(self, path: str, side: Side) -> bool:
        """Whether a person has removed a file that only this side has, although Git had taken it over without a question."""
        merges = [self.merges[0], *([side.branch.merge] if side.branch.merge is not None else self.merges[-1:])]
        automatic, name = [self.commits.automatic(merge) for merge in dict.fromkeys(merges)], self.commits.git_name(side.commit, path)
        if not all(item.result(name) and name not in item.conflicts for item in automatic):
            return False
        # A rebase stops at each commit, so somebody can have taken the whole wiki from the other branch at one of them.
        step = next((step for step in (side.branch.merge.steps if side.branch.merge is not None else ()) if path in self._new_files(step)), None)
        if step is not None and step.result is not None:
            return any(name in self.commits.files(step.result) for name in self._new_files(step))
        # The index can come from this side alone. A single file does not tell that.
        return self._has_own_files[side.number] or side is self.kept and len(self._own_files[side.number]) < 2

    def _new_files(self, step: Merge) -> set[str]:
        """Return the files that one of the commits in a rebase has added."""
        ours, theirs, *before = (self.commits.files(commit) for commit in (*step.sides, *step.earlier))
        return theirs.keys() - ours.keys() - set().union(*before)

    def is_asked(self, path: str, side: Side) -> bool:
        """Whether Git has asked about a file when it has merged a side with those that come before it."""
        merge = side.branch.merge
        if merge is None:
            return False
        automatic, name = self.commits.automatic(merge), self.commits.git_name(side.commit, path)
        # During a merge, Git knows what it has asked. It depends on the options of the merge.
        data = self.commits.read("AUTO_MERGE", name) if merge.in_progress else None
        return has_open_conflict(page_text(data), True) if data is not None else automatic.is_choice(name) or not automatic.result(name)

    def after_merges(self, *names: str) -> list[bytes]:
        """Return what a file has been after each of the merges, and right before the next one, the latest version first.

        The page in it can have had one of the other ``names`` before a later merge.
        """
        found = [self.commits.file(names[0]), *(self.commits.read_page(commit, name) for commit in self.decided for name in names)]
        return [data for data in dict.fromkeys(found) if data is not None and not has_open_conflict(page_text(data))]

    def edits(self, path: str) -> list[Edit]:
        """Return what somebody has changed on the page in a file since the first merge. Git can have followed the page to a new name after that."""
        found = [*self.commits.edits(path)]
        for page in self.at(path):
            named = {version.declaration for version in page.versions}
            for name in sorted({version.path for version in page.versions} - {path}):
                found += (edit for edit in self.commits.edits(name) if page_declaration(name, edit.before or edit.after or b"") in named)
        return found

    def _is_removed_again(self, page: Page, version: Version, path: str, text: str, before: str) -> bool:
        """Whether somebody has removed a text of one side by hand after the merge had brought it."""
        others = [other.text for other in page.others(version)]
        return any(has_own_line(page_text(edit.before or b""), text, before, others) and not has_own_line(page_text(edit.after or b""), text, before, others)
                   for edit in self.edits(path))

    def has_reached(self, page: Page, version: Version, path: str, now: str) -> bool:
        """Whether an edited page has anything that only one side has written, or somebody has removed this again.

        Otherwise, somebody has taken another version of the page before the edit.
        """
        written, others = page.written(version), [other.text for other in page.others(version)]
        return not written or any(has_own_line(now, *texts, others) or self._is_removed_again(page, version, path, *texts) for texts in written.values())

    def missing_texts(self, page: Page, version: Version, path: str, now: str) -> tuple[str, ...]:
        """Return the names of the texts that an edited page lacks, although the rest of this side has reached it."""
        return tuple(dict.fromkeys(name for (name, _), texts in page.written(version).items()
                                   if not has_text(now, *texts) and not self._is_removed_again(page, version, path, *texts)))

    def is_edited(self, path: str, now: bytes | None) -> bool:
        """Whether a person has changed a file since the merge, beyond the choice between the sides."""
        if self.commits.is_changed_later(path):
            return True
        if now is None:
            return False
        versions = [version for page in self.at(path) for version in page.versions]
        if any(is_same_text(now, version.data) for version in versions):
            return False
        # A later merge can have given another name to a page that somebody has edited.
        known = [version.text for version in versions]
        if any(has_own_line(page_text(now), page_text(edit.after or b""), page_text(edit.before or b""), known) for edit in self.edits(path)):
            return True
        named = page_declaration(path, now)
        if versions and named is not None and named not in [version.declaration for version in versions] and not self.has_new_lines(path, now):
            return False  # Somebody has removed the marks of a conflict in which Git had mixed the pages of two classes.
        is_made_by_git = self.commits.is_made_by_git(path, now)
        # An old version of Git cannot tell what it has made. Then a line that no page has comes from a person.
        return not is_made_by_git if is_made_by_git is not None else self.has_new_lines(path, now)

    def has_new_lines(self, path: str, now: bytes) -> bool:
        """Whether a file has a line that no page and no conflict in this file has."""
        lines = _lines(now) - self._all_lines
        return bool(lines) and not lines <= frozenset().union(*(
            _lines(self.commits.output("cat-file", "blob", identity, missing=True)) for merge in self.merges
            for identity in self.commits.automatic(merge).conflicts.get(self.commits.here.get(path, path), {}).values()))

    @cached_property
    def _all_lines(self) -> frozenset[str]:
        """The lines of all pages that any side has changed."""
        found = (side.version(path) for side in self.all for path, blob in side.tree.items() if path.startswith(FOLDERS) and any(
            tree.get(path) != blob for other in self.all for tree in (other.tree, *other.earlier_trees)))
        return frozenset().union(*(_lines(version.data) for version in found if version is not None))

    @cached_property
    def _names(self) -> dict[str, list[str]]:
        found: dict[str, set[str]] = {}
        for side in self.all:
            for path in side.tree:
                found.setdefault(portable_path_key(path), set()).add(path)
        return {key: sorted(names) for key, names in found.items()}

    def names(self, path: str) -> list[str]:
        """Return the names of a page and of all others that only differ from it in case.

        Not every file system tells them apart, and then Git leaves only one of the files.
        """
        return self._names.get(portable_path_key(path), [path])

    def version_about(self, declared: Declaration | None) -> Version | None:
        """Return the page of a class or module on the first side that has one."""
        return next((version for side in self.in_order if side.state is not None for path, owner in side.state.page_source_mappings.items()
                     if declaration(owner) == declared and (version := side.version(path)) is not None and version.declaration == declared), None)

    def is_name_of_person(self, path: str) -> bool:
        """Whether a person has created a page with this name on any side."""
        return any(side.has_page_of_person(name) for name in self.names(path) for side in self.all)


def lay_out_pages(sides: Sides, source: Source, layout: Layout) -> None:
    """Give each side its own version of every class and module page."""
    _Placement(sides, source, layout).run()


class _Placement:
    def __init__(self, sides: Sides, source: Source, layout: Layout):
        self.sides, self.commits, self.source, self.result = sides, sides.commits, source, layout
        self.given = {*layout.contents}  # Files that have a new content already.
        self.leaving: set[str] = set()  # Files with the page of a source that a sync does not read any more.
        self.crowded: set[str] = set()  # Names without a file, because another page has one that only differs in case.
        self.moved: dict[str, str] = {}  # Files with such a name, with the free one that they get.
        self.missing: dict[tuple[int, str], Version] = {}  # Versions without a file.
        self.places: dict[tuple[int, str], str] = {}  # The files of the versions that have a place.
        self.strays: dict[str, Version] = {}  # Edited pages in a file that belongs to another one.
        self.chosen: dict[Page, list[tuple[str, ...]]] = {}  # What somebody has decided in each file with this page.

    def content(self, path: str) -> bytes | None:
        if path in self.crowded:
            return None
        return self.result.contents.get(path) or (self.commits.file(path) if path not in self.leaving else None)

    def _miss(self, *versions: Version) -> None:
        self.missing |= {version.key: version for version in versions}

    def run(self) -> None:
        paths = sorted({path for side in self.sides.all for path in side.tree if path.startswith(FOLDERS)},
                       key=lambda path: (portable_path_key(path), path not in self.sides.kept.tree, path))
        holders: dict[str, str] = {}
        if self.source.selection is not None:
            self.leaving = {path for path in paths if (now := self.commits.file(path)) is not None and self._is_left_out(path, page_declaration(path, now))}
        for path in paths:
            if (holder := self._holder(path, holders)) is not None and self.commits.is_one_file(path, holder):
                self.crowded.add(path)
                self._miss(*(version for side in self.sides.all if (version := side.version(path)) is not None))
            elif holder is not None:
                self._settle(path)
                if path not in self.leaving:
                    self.moved[path] = path
            elif not self._is_settled(path):
                self._settle(path)
            if len({side.tree.get(path) for side in self.sides.all}) > 1 and self._has_page_of_person(path):
                versions = {side.tree[path]: Dropped(path, (WHOLE_PAGE,), side.commit, path) for side in self.sides.all if side.has_page_of_person(path)}
                self.result.of_persons[path] = tuple(versions.values()) if self.commits.file(path) is None else ()
        self._find_leftovers(paths)
        for path, version in [*self.strays.items()]:
            if self.missing.pop(version.key, None) is not None:  # Its page has no other file, so this is the one.
                self.places[version.key] = path
                del self.strays[path]
                self._name_missing_texts(self.sides.page(version), version, path)
        if self.missing or self.moved:
            self._lay_aside(paths)
        recorded = self.sides.kept.state.page_source_mappings if self.sides.kept.state is not None else {}
        for path in self.leaving:
            written = [name for name in self.sides.names(path) if name in self.result.contents]
            # A sync removes the leaving pages of the index itself, but another page can need the name before that.
            if not any(name == path or self.commits.is_one_file(name, path) for name in written) and (written or path not in recorded):
                self.result.removed.add(path)
        self.result.leaving = frozenset(self.leaving - self.result.contents.keys())
        placed = ((self.sides.all[number].version(path), place) for (number, path), place in self.places.items())
        for version, place in (*placed, *((version, path) for path, version in self.strays.items())):
            if version is None:
                continue
            number, path, page, side = version.side, version.path, self.sides.page(version), self.sides.all[version.side]
            if len(self.chosen.get(page, ())) == 1:  # If two files have different versions, nobody has decided between them.
                self.result.chosen[place] = self.chosen[page][0]
            before = page.earlier.get(number) or next(iter(page.earlier.values()), None)
            base = before[0] if before is not None else side.branch.base or self.sides.all[1].branch.base
            self.result.origins[place] = Origin(
                side.commit, path, base, number, tuple((self.sides.all[other.side].commit, other.path) for other in page.others(version)))

    def _find_leftovers(self, paths: list[str]) -> None:
        """Find the pages that Git has left under a name that no branch has now, for example between two picked commits."""
        known = {portable_path_key(path) for path in paths}
        for path in self._files():
            if portable_path_key(path) in known or (now := self.content(path)) is None or (declared := page_declaration(path, now)) is None or (
                    has_open_conflict(page_text(now))):
                continue
            is_recorded = self.commits.state_with_page(path, *declared) is not None
            if not self.source.is_selected(declared) and (is_recorded or self.commits.is_made_by_git(path, now)):
                self.leaving.add(path)
            elif is_recorded:
                continue  # The history tells whose page it is.
            elif self.commits.is_made_by_git(path, now):
                self.result.removed.add(path)
            elif any(edit.before is not None for edit in self.commits.edits(path)):
                self._stray(path, declared)

    def _stray(self, path: str, declared: Declaration | None) -> bool:
        """Leave an edited page to the class or module that it describes, although Git has put it under a wrong name."""
        if (version := self.sides.version_about(declared)) is None:
            return False
        self.strays[path] = version
        return True

    def _files(self) -> list[str]:
        return sorted(f"{folder}{file.name}" for folder in FOLDERS for file in (self.commits.root / folder).glob("*.md"))

    def _has_page_of_person(self, path: str) -> bool:
        """Whether the wiki has the page that a person has created with this name on any side."""
        return any(side.has_page_of_person(path) for side in self.sides.all) and (
            now := self.content(path)) is not None and page_declaration(path, now) is None

    def _holder(self, path: str, holders: dict[str, str]) -> str | None:
        """Return the page of another class or module that keeps this name, because both only differ in case."""
        if len(self.sides.names(path)) == 1 or self.content(path) is None or not self.sides.at(path):
            return None
        holder = holders.setdefault(portable_path_key(path), path)
        # If a person has such a page as well, the sync stops, and nothing may move before that.
        return holder if holder != path and not any(map(self._has_page_of_person, self.sides.names(path))) else None

    def _is_settled(self, path: str) -> bool:
        """Whether all sides have the same page, or only one side has changed it, and the wiki has this version."""
        blobs = {side.tree.get(path) for side in self.sides.all}
        before = {tree.get(path) for side in self.sides.all for tree in side.earlier_trees}
        changed = blobs - before
        if None in blobs or path in self.given or path in self.leaving or len(blobs) > 1 and len(changed) != 1 or not self.commits.has_version(path, next(iter(changed or blobs))):
            return False
        if len(blobs) == 1:
            return True
        if len({path in side.state.tombstones for side in self.sides.all if side.state is not None}) > 1:
            return False  # Only one side has seen the class or file go. Without that, a similar one could seem to be the same.
        version = self.sides.all[0].version(path)
        if version is None:
            return True
        page = self.sides.page(version)
        # If the source of one version is left out now, the index can still name that one for the file.
        return len(page.versions) == len(self.sides.all) and all(other.path == path for other in page.versions) and len(
            {self.source.is_selected(other.declaration) for other in page.versions}) == 1

    def _settle(self, path: str) -> None:
        """Give a file the version that belongs there. All others need another place."""
        sides, now, pages = self.sides, self.content(path), self.sides.at(path)
        left_out = [version for page in pages for version in page.versions if version.path == path and not self._counts(version, page)]
        self._miss(*left_out)
        pages = [page for page in pages if any(version.path == path and version not in left_out for version in page.versions)]
        if left_out and not pages and now is not None and (named_now := page_declaration(path, now)) is not None:
            # Git has followed another page to this name.
            if not sides.is_edited(path, now):
                self.leaving.add(path)
            else:
                self._stray(path, named_now)
            return
        named = {page: [version for version in page.versions if version.path == path and version not in left_out] for page in pages}
        versions = [version for versions in named.values() for version in versions]
        if not pages:
            return
        if now is None:
            is_removed = self.commits.is_changed_later(path) and any(
                page_declaration(path, edit.before or b"") in [version.declaration for version in versions] for edit in self.commits.edits(path) if edit.after is None)
            if path in self.leaving or not is_removed and len(versions) < len(sides.all):  # If all of them have it, a person has removed it.
                self._miss(*versions)
            return
        declared = page_declaration(path, now)
        if declared is None and sides.is_name_of_person(path):
            self._miss(*versions)  # If a class needs the name of a page that belongs to a person, the sync stops.
            return
        stays, is_edited = next((page for page in pages if page.is_merged(now)), None), False
        if stays is not None:
            best = named[stays][0]
        elif not (is_edited := sides.is_edited(path, now)):
            stays = pages[0]
            best = self._best(stays, named[stays])
            self._miss(*(version for version in stays.versions if version is not best and stays.is_changed(version)))
            if not is_same_text(now, best.data):
                self.result.contents[path] = best.data
        elif (stays := next((page for page in pages if declared in [version.declaration for version in page.versions]), None)) is None:
            if self._stray(path, declared):
                self._miss(*versions)
            return
        else:
            text = page_text(now)
            left = [version for version in stays.versions if stays.is_changed(version) and not sides.has_reached(stays, version, path, text)]
            best = self._best(stays, [version for version in named[stays] if version not in left] or named[stays])
            self._miss(*(version for version in left if version is not best))
            for version in stays.versions:
                if version not in left:
                    self._name_missing_texts(stays, version, path)
        if self.missing.keys() & {version.key for version in stays.versions}:
            self._choose(path, stays, len(pages) > 1, is_edited)
        self.places[best.key] = path
        for page in pages:
            if page is not stays:
                self._miss(*named[page])

    def _counts(self, version: Version, page: Page) -> bool:
        """Whether a sync still needs a version of a page. If its source is left out now, the class can only have come from there to another file."""
        return self.source.is_selected(version.declaration) or any(
            self.source.is_selected(other.declaration) and self.source.definitions(other.declaration) for other in page.versions)

    def _is_left_out(self, path: str, found: Declaration | None) -> bool:
        """Whether a file has a page whose source a sync does not read any more."""
        if found is None or self.source.is_selected(found):
            return False
        return not any(self._counts(version, page) for page in self.sides.at(path) for version in page.versions if version.declaration == found)

    def _name_missing_texts(self, page: Page, version: Version, path: str, now: str | None = None) -> None:
        """Name what an edited page lacks. Git can have asked about lines that do not belong together, or somebody has only copied a part."""
        if parts := self.sides.missing_texts(page, version, path, now if now is not None else page_text(self.content(path) or b"")):
            self.result.dropped.append(Dropped(path, parts, self.sides.all[version.side].commit, version.path))

    def _best(self, page: Page, here: list[Version]) -> Version:
        """Return the version that stands for a file, preferably one that its side has changed."""
        here = [version for version in here if self.source.is_selected(version.declaration)] or here
        here.sort(key=lambda version: version.side != self.sides.kept.number)
        return here[0] if page.is_changed(here[0]) else next(filter(page.is_changed, here), here[0])

    def _choose(self, path: str, page: Page, is_shared: bool, is_edited: bool) -> None:
        """Find out what somebody has decided about the texts of a page, unless nobody has seen them side by side."""
        sides = self.sides
        if not is_edited and not any(sides.is_asked(path, sides.all[version.side]) for version in page.versions if page.is_changed(version)):
            return
        declarations = [version.declaration for version in page.versions]
        # If the pages of two classes have this name, Git can have put the text of one on the page of the other one.
        names = dict.fromkeys((path, *(version.path for version in page.versions)))
        found = tuple(page_text(data) for data in sides.after_merges(*names) if page_declaration(path, data) in declarations and (
            is_edited or not is_shared or any(is_same_text(data, version.data) for version in page.versions)))
        if found:
            self.chosen.setdefault(page, []).append(found)

    def _is_elsewhere(self, version: Version, page: Page) -> bool:
        """Whether Git has followed a page to its other name, or a person has decided about it."""
        for path in {other.path for other in page.versions}:
            if (now := self.content(self.moved.get(path, path))) is not None and (
                    path != version.path and page.is_merged(now)
                    or self.sides.is_edited(path, now) and page_declaration(path, now) in [other.declaration for other in page.versions]
                    and self.sides.has_reached(page, version, path, page_text(now))):
                return True
        return False

    def _is_dropped(self, version: Version) -> bool:
        """Whether a person has removed a page. If a sync asks somebody to move a page of their own with this name, that does not count."""
        return version.path not in self.leaving and self.sides.is_dropped(version.path, self.sides.all[version.side]) and (
            not self.sides.is_name_of_person(version.path))

    def _is_needed(self, version: Version, page: Page, number: Counter) -> bool:
        definitions, side = self.source.definitions(version.declaration), self.sides.all[version.side]
        if self.content(version.path) is None and version.path not in self.crowded:
            is_dropped = self._is_dropped(version)
            if side is self.sides.kept:
                return not is_dropped  # The index lists it, unless a person has removed it.
            if is_dropped and not definitions:
                return False  # Somebody has dropped the class together with its page.
        others = page.others(version)
        if not others and version.text.startswith(FORMER):
            return True  # Other history pages can link to it.
        # A sync writes a page without a text of its own anew if necessary.
        known = [*(other.data for other in others), *(data for _, data in page.earlier.values())] if others and self._is_gone(page) else []
        return page.is_changed(version) and (version.has_own_text(known) or not known and page.has_dropped(version)) or (
            number[version.declaration] < min(version.number(), definitions))

    def _is_gone(self, page: Page) -> bool:
        """Whether nothing has the class or file of a page any more. Then one history page is enough."""
        return not any(self.source.definitions(version.declaration) for version in page.versions)

    def _place_on_history_page(self, version: Version, page: Page) -> bool:
        """Give the history page of another side the version that has the texts, unless both sides have written some."""
        other = next((other for other in page.others(version) if other.key in self.places), None)
        if other is None or other.declaration != version.declaration or not self._is_gone(page) or any(
                page.has_more(data, version) for data in (other.data, self.content(self.places[other.key]) or b"")):
            return False
        place = self.places.pop(other.key)
        self.result.contents[place] = version.data
        self.places[version.key] = place
        return True

    def _lay_aside(self, paths: list[str]) -> None:
        """Find a place for the versions that are not in the wiki, as far as somebody needs them."""
        files = {path: data for path in {*self.given, *paths, *self._files()} if (data := self.content(path)) is not None}
        recorded = {portable_path_key(page) for state in self.sides.states() for page in state.page_source_mappings}
        # An earlier sync can have stopped right after this step, without a chance to remove its files.
        numbered: dict[str, list[str]] = {}
        for path in sorted(files):
            if (match := _NUMBERED.fullmatch(path)) is not None and portable_path_key(path) not in recorded:
                numbered.setdefault(f"{match[1]}.md", []).append(path)
        left = {key: name for key, version in sorted(self.missing.items()) for name in numbered.get(version.path, ()) if is_same_text(files[name], version.data)}
        used = {portable_path_key(path) for path in files}
        # The name of a page that is missing at the moment belongs to its class.
        taken = used | recorded
        for path in self.moved:
            # The whole file moves, because somebody can have edited it.
            place = self.moved[path] = _free_name(path, taken)
            self.result.contents.pop(path, None)
            self.result.contents[place] = files[place] = files.pop(path)
            self.result.aside.add(place)
            self.result.removed.add(path)
            self.crowded.add(path)
            taken.add(portable_path_key(place))
            self.places = {key: place if name == path else name for key, name in self.places.items()}
            self.strays = {place if name == path else name: version for name, version in self.strays.items()}
        # A former page does not count, because its class can have another one.
        number = Counter(page_declaration(path, data) for path, data in files.items()
                         if path not in left.values() and not page_text(data).startswith(FORMER))
        for key, version in sorted(self.missing.items()):
            page, path, place = self.sides.page(version), version.path, left.get(key)
            if not self._counts(version, page):
                self._name_missing_texts(page, version, path, "")
                continue
            if key in self.places or place is None and (self._is_elsewhere(version, page) or not self._is_needed(version, page, number)):
                if key not in self.places and self.content(path) is None and not self._is_elsewhere(version, page) and self._is_dropped(version):
                    self._name_missing_texts(page, version, path)
                for other in page.others(version)[:1]:
                    self.result.names.setdefault(path, other.path)
                continue
            if place is None and self._place_on_history_page(version, page):
                continue
            if place is None:
                place = path
                if portable_path_key(path) in used:
                    place = _free_name(path, taken)
                self.result.contents[place] = version.data
            if place != path:
                self.result.aside.add(place)
            self.places[key] = place
            used.add(portable_path_key(place))
            taken.add(portable_path_key(place))
            number[version.declaration] += not version.text.startswith(FORMER)
        self._follow_links()

    def _follow_links(self) -> None:
        """Bring back what the history pages of a side link to, for example the page of the file that had the class."""
        waiting = [*self.places]
        while waiting:
            number, path = waiting.pop()
            version = self.sides.all[number].version(path)
            if version is None or self.source.definitions(version.declaration):
                continue  # A sync writes the links of current pages anew.
            for folder, name in _LINK.findall(version.text):
                linked = self.missing.get((number, f"{folder or path.partition('/')[0]}/{name}"))
                if linked is None or not self._counts(linked, self.sides.page(linked)) or linked.key in self.places or any(
                        self.content(name) is not None for name in self.sides.names(linked.path)) or any(
                        self.content(other.path) is not None for other in self.sides.page(linked).others(linked)):
                    continue
                self.result.contents[linked.path] = linked.data
                self.places[linked.key] = linked.path
                waiting.append(linked.key)


def _free_name(path: str, taken: Set[str]) -> str:
    stem = path.removesuffix(".md")
    return next(name for n in count(2) if portable_path_key(name := f"{stem}_{n}.md") not in taken)


def _lines(data: bytes | None) -> frozenset[str]:
    """Return the lines of a page. If it has conflicts, both versions count."""
    text = page_text(data or b"")
    found = versions(text) or Versions(text, text)
    return frozenset(line for version in {found.ours, found.theirs} for row in version.split("\n") if (line := row.strip()))


def page_before(path: str, state: SyncManifest, owner: ManifestPageSource, before: SyncManifest) -> str | None:
    """Return the page from before the two branches that one of them continues with this name, unless it is a new one."""
    source, name = declaration(owner)
    several = name is not None and any(manifest.sources.get(source, {}).get("entities", []).count(name) > 1 for manifest in (state, before))
    if not several and before.page_source_mappings.get(path) == owner:
        return path if path not in before.tombstones else None
    pages = {other: page for page, other in before.page_source_mappings.items() if page not in before.tombstones}
    if several and name is not None:
        earlier = continued_definitions(before, state, source, name).get(owner)
        if earlier is not None:
            return pages.get(earlier)
    elif owner in pages:
        return pages[owner]
    # The class can have moved with its page. Otherwise, another one has got the name.
    there = before.page_source_mappings.get(path)
    if there is None or there not in pages or there.scope != owner.scope or there in state.page_source_mappings.values():
        return None
    texts = [recorded_texts(manifest, item) for manifest, item in ((state, owner), (before, there))]
    return path if texts[0] is not None and texts[1] is not None and not are_unrelated(texts[0], texts[1]) else None


def _definitions(source_root: Path, found: Declaration) -> int:
    source, name = found
    file = source_root / source
    if name is None or not file.is_file():
        return int(file.is_file())
    return len(re.findall(rf"\b(?:class|interface|struct|enum|trait|type|object|record|union|protocol|data|newtype)\s+{re.escape(name)}\b",
                          file.read_text(encoding="utf-8", errors="replace")))


__all__ = ["Dropped", "FOLDERS", "Layout", "Origin", "Page", "Side", "Sides", "Source", "Version", "lay_out_pages", "page_before"]

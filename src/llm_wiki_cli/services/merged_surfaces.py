"""Flow and workflow pages that a merge has brought from another branch.

The index that stays after a merge only names the pages of its own branch. A
sync leaves a page alone if it does not know whose it is, and stops if the name
of a workflow page depends on that. A workflow page has the name of its
function. If functions in several files share a name, each of their pages gets a
longer one that also stands for the file. So a branch that adds the second
function also gives the page of the first one another name.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Set
from dataclasses import dataclass, replace
import json
from pathlib import Path
import re

from llm_wiki_engine.markdown_sections import exact_section_body
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind
from llm_wiki_engine.wiki_surface_index import SURFACE_INDEX_FILENAME

from .described_pages import page_text
from .merge_conflicts import Versions, combine_section, has_open_conflict, has_text
from .merged_pages import Dropped, Layout, Sides, Source
from .wiki_commits import WikiCommits
from .workflow_migration import continues_page, has_generated_surface_shape, has_neutral_generated_behavior

_SURFACES = (f"{PageKind.WORKFLOWS.value}/", f"{PageKind.FLOWS.value}/")
_WORKFLOWS = _SURFACES[0]
_ENTRY_POINT = re.compile(r"\*\*Entry point:\*\* `([^`]+)`")
_FILE_IN_NAME = re.compile(r"__[0-9a-f]{12}(?:_[1-9][0-9]*)?\.md$")
_LINKED_PAGE = re.compile(r"""(\]\(\s*<?|\]:\s*<?|href=["'])[^\s<>"')]*\.md\b""")


@dataclass(frozen=True)
class _Page:
    """A flow or workflow page, as far as this module has to know it."""

    entry: str | None  # What it describes, if it is a whole generated page.
    written: str | None  # What a person has written on it.
    generated: str  # What a sync has written on it, apart from its title.

    @classmethod
    def read(cls, path: str, data: bytes | None) -> _Page:
        kind, text = PageKind(path.partition("/")[0]), page_text(data or b"")
        if not has_generated_surface_shape(kind, text):
            return cls(None, None, "")
        found = _ENTRY_POINT.search(text)
        return cls(
            found[1] if found is not None and not has_open_conflict(text) else None,
            None if has_neutral_generated_behavior(kind, text) else exact_section_body(text, "Behavior") or "",
            _generated(text),
        )


@dataclass(frozen=True)
class _Version:
    """A flow or workflow page as the index of a branch has it."""

    commit: str
    path: str
    source: str  # The file of its function.


def is_about_another_function(version: str, page: str, source: Source | None, files: tuple[str | None, str | None] = (None, None)) -> bool:
    """Whether a text on one version of a workflow page does not belong on the ``page``, although both have one name.

    ``run`` and ``_run`` have the same page, one after the other. The new one
    can be the old one with another name or in another ``file``. Then it makes
    most of the same calls, and the old one is gone.
    """
    if not all(has_generated_surface_shape(PageKind.WORKFLOWS, text) for text in (version, page)):
        return False
    then, now = (found[1] if (found := _ENTRY_POINT.search(text)) is not None else "" for text in (version, page))
    if then == now and (None in files or files[0] == files[1]):
        return False
    is_there = source is not None and files[0] is not None and source.has_function(files[0], then.removeprefix(f"{Path(files[0]).stem}."))
    return is_there or not continues_page(version, page)


def _generated(page: str) -> str:
    """Return what a sync has written on a flow or workflow page, apart from its title."""
    return page.partition("\n")[2].partition("\n## Behavior")[0].strip()


class WorkflowWriters:
    """Find the branches that write about the function that a workflow page describes now."""

    def __init__(self, sides: Sides, source: Source | None):
        self.sides, self.source = sides, source
        self._rows: list[dict[str, str]] | None = None

    def _files(self, path: str) -> list[str | None]:
        if self._rows is None:
            self._rows = [_sources(self.sides.commits.read(side.commit, SURFACE_INDEX_FILENAME)) for side in self.sides.all]
        return [row.get(path) for row in self._rows]

    def _versions(self, path: str) -> dict[int, str]:
        return {side.number: page_text(data) for side in self.sides.all if (data := self.sides.commits.read_page(side.commit, path)) is not None}

    def others(self, path: str, page: str | None, former: str | None = None) -> set[int]:
        """Return the numbers of the sides whose version of a workflow page is about another function.

        Look at the versions under a ``former`` name if Git has put one of them here.
        """
        if page is None or not path.startswith(_WORKFLOWS):
            return set()
        texts, own = self._versions(former or path), _generated(page)
        if all(_generated(text) == own for text in texts.values()):
            return set()
        file = next((self._files(path)[number] for number, text in self._versions(path).items() if _generated(text) == own), None)
        return {number for number, text in texts.items() if is_about_another_function(
            text, page, self.source, (self._files(former or path)[number], file))}


class MergedSurfaces:
    """Tell the sync about the pages that only the index of another branch names, and keep the texts of all branches.

    If it is uncertain to which function a text in the wiki belongs, this says
    nothing about all functions with this name. Then the sync decides as if
    nobody had told it anything, and may stop.
    """

    def __init__(self, sides: Sides, layout: Layout, taken: Set[str]):
        self.sides, self.layout, self.commits = sides, layout, sides.commits
        self.taken = taken  # Their text comes from another page, because a function seems to have a new name.
        self.rows = [_sources(self.commits.read(side.commit, SURFACE_INDEX_FILENAME)) for side in sides.all]
        self.known = self.rows[sides.kept.number]
        # The pages of all functions with one name, in the branches and before them.
        self.recorded: dict[str, list[_Version]] = defaultdict(list)
        self.earlier: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for side, row in zip(sides.all, self.rows):
            for path, source in row.items():
                self.recorded[_short(path)].append(_Version(side.commit, path, source))
        self.unchanged = set[str]()
        for commit in {commit for side in sides.all for commit in side.branch.earlier}:
            for path, blob in self.commits.pages(commit).items():
                if path.startswith(_SURFACES):
                    self.earlier[_short(path)].append((commit, path))
                    self.unchanged.add(blob)
        self._pages: dict[tuple[str, str], _Page] = {}

    def find(self) -> None:
        self._separate_texts()
        groups: dict[str, set[str]] = {_short(path): set() for row in self.rows for path in row if path not in self.known}
        self.commits.prepare((version.commit, version.path) for name in groups for version in self.recorded[name])
        self.commits.prepare(place for name in groups for place in self.earlier[name])
        files = (f"{folder}{file.name}" for folder in _SURFACES for file in (self.commits.root / folder).glob("*.md"))
        here = {path for path in (*files, *self.layout.contents) if path.startswith(_SURFACES) and self._content(path) is not None}
        for path in here:
            if (name := _short(path)) in groups:
                groups[name].add(path)
        for name, paths in groups.items():
            certain = {path: source for path in sorted(paths) if (source := self._source(path)) is not None}
            for path, source in certain.items():
                self._bring_texts(name, path, source)
            if any(map(self._has_text, paths - certain.keys())):
                continue
            # The wiki can have the page of one function under both of its names. The sync looks for the one in its index.
            pages = {(source, self._now(path).entry): path for path, source in certain.items() if path in self.known and path.startswith(_WORKFLOWS)}
            for path, source in certain.items():
                if path in self.known:
                    continue
                page = pages.get((source, self._now(path).entry)) if path.startswith(_WORKFLOWS) else None
                if page is not None and self._can_go(name, path, page):
                    self.layout.contents.pop(path, None)
                    if self.commits.file(path) is not None:
                        self.layout.removed.add(path)
                else:
                    self.layout.surfaces[path] = source
        self._collect_texts()

    def _separate_texts(self) -> None:
        """Give a page the text of its own function if the branches have created pages with the same name for different functions."""
        created: dict[str, set[str]] = defaultdict(set)
        for row in self.rows:
            for path, source in row.items():
                created[path].add(source)
        shared = [path for path, sources in created.items() if len(sources) > 1 and all(page != path for _, page in self.earlier[_short(path)])]
        self.commits.prepare((version.commit, path) for path in shared for version in self.recorded[_short(path)] if version.path == path)
        for path in shared:
            if self._content(path) is None:
                continue
            now, versions = self._now(path), [version for version in self.recorded[_short(path)] if version.path == path and self._has(version)]
            own = [version for version in versions if self._then(version).generated == now.generated]
            texts = {self._then(version).written for version in versions}
            if now.written is not None and own and now.written in texts - {self._then(version).written for version in own}:
                self.layout.contents[path] = self.commits.read(own[0].commit, path) or b""

    def _content(self, path: str) -> bytes | None:
        return self.layout.contents.get(path) or (self.commits.file(path) if path not in self.layout.removed else None)

    def _now(self, path: str) -> _Page:
        return _Page.read(path, self._content(path))

    def _has(self, version: _Version) -> bool:
        return self.commits.read(version.commit, version.path) is not None

    def _then(self, version: _Version) -> _Page:
        return self._page(version.commit, version.path)

    def _page(self, commit: str, path: str) -> _Page:
        if (commit, path) not in self._pages:
            self._pages[commit, path] = _Page.read(path, self.commits.read(commit, path))
        return self._pages[commit, path]

    def _has_text(self, path: str) -> bool:
        """Whether a file has a generated page on which somebody has written, or one that Git has not finished."""
        text = page_text(self._content(path) or b"")
        return "**Entry point:** `" in text and (has_open_conflict(text) or not has_neutral_generated_behavior(PageKind(path.partition("/")[0]), text))

    def _source(self, path: str) -> str | None:
        """Return the file of the function on a page, if the page is one that a branch has under this name.

        Git can have put another page into the file, and a person can have
        written one of their own.
        """
        now, found = self._now(path), [version for version in self.recorded[_short(path)] if self._has(version)]
        versions = [version for version in found if version.path == path]
        if now.entry is None or now.entry not in [self._then(version).entry for version in versions]:
            return None
        if len(versions) == len(self.sides.all) and len({version.source for version in versions}) == 1:
            sources = {versions[0].source}  # Both branches can have changed it.
        else:
            sources = {version.source for version in versions if self._then(version).generated == now.generated}
        # The merge or this sync can have brought the text from another page. Then a workflow page has to be about the same function.
        writers = [version for version in found if self._then(version).written == now.written]
        is_brought = path in self.taken or bool(writers) and all(version.path != path for version in writers)
        if now.written is not None and is_brought and path.startswith(_WORKFLOWS):
            sources &= {version.source for version in writers if self._then(version).entry == now.entry}
        return sources.pop() if len(sources) == 1 else None

    def _before(self, name: str, *pages: str) -> list[str | None]:
        """Return the texts that these pages had before the branches."""
        return [self._page(commit, path).written for commit, path in self.earlier[name] if path in pages] or [None]

    def _bring_texts(self, name: str, path: str, source: str) -> None:
        """Bring a text to the page of its function if another branch has changed it on a page with another name, and nobody has changed it here."""
        for version in self.recorded[name]:
            if version.path == path or version.source != source or self._then(version).entry != self._now(path).entry:
                continue
            own, here, before = self._then(version).written, self._now(path).written, self._before(name, path, version.path)
            if own is None or own in (here, *before) or here not in before:
                continue
            kind, text = PageKind(path.partition("/")[0]), page_text(self.commits.read(version.commit, version.path) or b"")
            self.layout.contents[path] = combine_section(
                Versions(text, text), page_text(self._content(path) or b""), "Behavior",
                lambda body, kind=kind: has_neutral_generated_behavior(kind, f"## Behavior\n\n{body}\n")).text.encode("utf-8")
            rows = (replace(row, parts=tuple(part for part in row.parts if part != "Behavior")) if (row.commit, row.page) == (version.commit, version.path) else row
                    for row in self.layout.dropped)
            self.layout.dropped = [row for row in rows if row.parts]

    def _can_go(self, name: str, path: str, page: str) -> bool:
        """Whether a page has no text, or one that is also on the other ``page`` of its function or in a commit.

        If the text of a branch is not on the page of its function at the end,
        the sync names it.
        """
        own = self._now(path).written
        return own is None or own in (self._now(page).written, *self._before(name, path, page), *(self._then(version).written for version in self.recorded[name]))

    def _collect_texts(self) -> None:
        """Remember what each branch has written about its functions, unless a person has changed the page since then."""
        commits, layout = self.commits, self.layout
        changed = [version for versions in self.recorded.values() for version in versions
                   if commits.pages(version.commit).get(version.path, "") not in self.unchanged]
        commits.prepare((version.commit, version.path) for version in changed)
        for commit, path, source in ((version.commit, version.path, version.source) for version in changed):
            own, name = self._page(commit, path).written, _short(path)
            if own is None or own in self._before(name, *(page for _, page in self.earlier[name])):
                continue
            if own == self._now(path).written or not commits.is_changed_later(path):
                layout.texts.append(Dropped(path, ("Behavior",), commit, path, source))
        sources = {(version.commit, version.path): version.source for versions in self.recorded.values() for version in versions}
        layout.dropped = [replace(row, source=sources.get((row.commit, row.page))) if row.path == row.page else row for row in layout.dropped]


def name_lost_texts(commits: WikiCommits, layout: Layout, is_preview: bool = False) -> None:
    """Name what a branch has written about a function that is not on its page after the sync.

    If the function is gone or has moved, the text only has to be on any page.
    A preview has not written the pages yet, so this does not look at their
    names there.
    """
    pages = _sources(_read(commits, SURFACE_INDEX_FILENAME))
    named = {(row.commit, row.page) for row in layout.dropped}
    texts: list[str] = []
    for row in layout.texts:
        own = _Page.read(row.page, commits.read(row.commit, row.page)).written
        if own is None or (row.commit, row.page) in named:
            continue
        page = None if is_preview else _page_of_function(commits, row, pages)
        if page is None:
            texts = texts or [page_text(path.read_bytes()) for folder in _SURFACES for path in sorted((commits.root / folder).glob("*.md"))]
        if not any(_has_words(text, own) for text in (texts if page is None else [page_text(_read(commits, page) or b"")])):
            layout.dropped.append(row)
    layout.dropped = [replace(row, path=_page_of_function(commits, row, pages) or row.path) for row in layout.dropped]


def _has_words(page: str, text: str) -> bool:
    """Whether a page has a text. A link in it can lead to a page that has another name now."""
    return has_text(page, text) or has_text(_LINKED_PAGE.sub(r"\1", page), _LINKED_PAGE.sub(r"\1", text))


def _page_of_function(commits: WikiCommits, dropped: Dropped, pages: Mapping[str, str]) -> str | None:
    """Return the page that the function of a text has now."""
    if dropped.source is None:
        return None
    folder, entry = f"{dropped.page.partition('/')[0]}/", _Page.read(dropped.page, commits.read(dropped.commit, dropped.page)).entry
    found = [path for path, source in pages.items() if source == dropped.source and path.startswith(folder) and _Page.read(path, _read(commits, path)).entry == entry]
    return found[0] if len(found) == 1 else None


def _read(commits: WikiCommits, name: str) -> bytes | None:
    """Return a file of the wiki as it is now, after the sync."""
    path = commits.root / name
    return path.read_bytes() if path.is_file() else None


def _short(path: str) -> str:
    """Return the name that the workflow pages of all functions with one name share."""
    return portable_path_key(_FILE_IN_NAME.sub(".md", path) if path.startswith(_WORKFLOWS) else path)


def _sources(index: bytes | None) -> dict[str, str]:
    """Return the flow and workflow pages in an index, each with the file of its function."""
    try:
        payload = json.loads(index or b"{}")
    except ValueError:
        return {}
    rows = payload.get("pages") if isinstance(payload, Mapping) else None
    return {
        row["canonical_path"]: row["source_path"] for row in (rows if isinstance(rows, list) else ())
        if isinstance(row, Mapping) and row.get("kind") in (PageKind.WORKFLOWS.value, PageKind.FLOWS.value)
        and isinstance(row.get("canonical_path"), str) and isinstance(row.get("source_path"), str)
    }


__all__ = ["MergedSurfaces", "name_lost_texts"]

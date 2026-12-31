"""Resolve what a merge leaves in a wiki.

The index files belong together, so all of them come from one side. On the
pages, the texts of people from both sides are kept. A sync then does the rest.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from functools import cached_property
import json
from pathlib import Path
import re
from typing import Any

from llm_wiki_engine.knowledge_evidence import sha256_bytes
from llm_wiki_engine.knowledge_governance import GovernanceError, GovernanceLedger
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.markdown_sections import exact_section_body, index_custom_sections
from llm_wiki_engine.source_retirement import historical_entity_semantics
from llm_wiki_engine.source_selection import resolve_source_selection
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME, ManifestPageSource, SyncManifest, generated_semantics_for_file
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind

from .bootstrap_runtime import GENERATED_NOTES, build_entity_occurrence_page_map, build_module_page_map, shown_semantics
from .described_pages import FORMER, TABLES, Declaration, described_declaration, generated_page, page_declaration, page_scope, page_text, recorded_texts
from .merge_conflicts import (
    WHOLE_PAGE, Combined, Key, Losses, Versions, combine_described, combine_index, combine_log, combine_section, combine_whole, has_open_conflict, has_own_line,
    has_stray_mark, has_text, known_texts, own_texts, versions,
)
from .merged_pages import FOLDERS, Dropped, Layout, Side, Sides, Source, lay_out_pages
from .merged_surfaces import MergedSurfaces, WorkflowWriters
from .unfinished_merges import Branch
from .wiki_commits import Edit, WikiCommits, is_same_text, state_files
from .workflow_migration import has_generated_surface_shape, has_neutral_generated_behavior

_NOTED_PAGES = ("dependencies.md", "load-order.md", "api-contracts.md")  # Generated pages with a section for people.
_ENTRY_POINT = re.compile(r"\*\*Entry point:\*\* `([^`]+)`")
_MODULE_LINK = re.compile(r"\]\(\.\./(modules/[^)]+\.md)\)")
_WHOLE_FILE = "the whole file"


@dataclass(frozen=True)
class KeptState:
    """The complete state of one side, with the files that the wiki lacks or has from the other side."""

    commit: str
    manifest: SyncManifest
    files: Mapping[str, bytes]
    current: bool  # Whether it is the one of the current branch.


@dataclass(frozen=True)
class Resolution:
    """The new text of a file, or the reason why a person has to decide."""

    text: str | None = None
    action: str = ""
    reason: str | None = None


def listed(paths: list[str], limit: int = 5) -> str:
    return ", ".join(paths[:limit]) + (f" and {len(paths) - limit} more" if len(paths) > limit else "")


def open_source_conflicts(commits: WikiCommits, src_dir: str | Path) -> str | None:
    """Say which source files still have conflicts. Nothing in the wiki can be decided before.

    Another project in the same repository does not matter, and neither does
    Markdown. Everything else can be code or a configuration.
    """
    top, source = commits.top.resolve(), Path(src_dir).resolve()
    sources = [path for path in commits.open_conflicts()[1] if (top / path).is_relative_to(source) and not path.lower().endswith(".md")]
    return f"{len(sources)} source file(s) still have merge conflicts: {listed(sources)}. Resolve them first, because the wiki describes the source." if sources else None


def state_to_keep(commits: WikiCommits, hashes: Mapping[str, str]) -> KeptState | None:
    """Choose the side whose last sync differs from the current source in the fewest files."""
    best: tuple[int, KeptState] | None = None
    for commit in commits.sides:
        manifest = commits.manifest(commit)
        if manifest is None or manifest.artifact_hashes is None:
            continue
        files = state_files(commits, commit, manifest.artifact_hashes.to_payload())
        root = commits.read(commit, MANIFEST_FILENAME)
        if files is None or root is None:
            continue
        changed = sum((manifest.sources.get(path) or {}).get("hash") != hashes.get(path) for path in hashes.keys() | manifest.sources.keys())
        if best is None or changed < best[0]:
            best = changed, KeptState(commit, manifest, {**files, MANIFEST_FILENAME: root}, commit == commits.sides[0])
    return best[1] if best is not None else None


# Files that belong to no class or module


def combine_file(path: str, files: Versions, page: str, chosen: Iterable[str] = (), generated: str | None = None) -> Combined | None:
    """Combine two versions of a file on a page, which can be a newly ``generated`` one. Return nothing if it has no place for people that a sync knows."""
    folder = path.partition("/")[0]
    if path == "log.md":
        return Combined(combine_log(files))
    if path == "index.md":
        return combine_index(files, page, chosen, generated)
    for kind in (PageKind.WORKFLOWS, PageKind.FLOWS):
        if folder == kind.value:
            is_generated = all(has_generated_surface_shape(kind, text) for text in (files.ours, files.theirs))
            return combine_section(files, page, "Behavior", _is_neutral(kind), chosen) if is_generated else None
    if folder == PageKind.INFRASTRUCTURE.value or path in _NOTED_PAGES:
        return combine_section(files, page, "Notes", _is_default_note, chosen)
    return None


def _is_neutral(kind: PageKind) -> Callable[[str], bool]:
    return lambda text: has_neutral_generated_behavior(kind, f"## Behavior\n\n{text}\n")


def _is_default_note(text: str) -> bool:
    return " ".join(text.split()) in GENERATED_NOTES


def _own_texts(path: str, text: str) -> dict[str, str]:
    """Return what people have written on a page, by the names of its parts."""
    folder = path.partition("/")[0]
    if path == "index.md":
        return {title.lstrip("# "): body for title, body in index_custom_sections(text, text.partition("\n")[0]).items()}
    for kind in (PageKind.WORKFLOWS, PageKind.FLOWS):
        if folder == kind.value and has_generated_surface_shape(kind, text):
            return {} if has_neutral_generated_behavior(kind, text) else {"Behavior": exact_section_body(text, "Behavior") or ""}
    if folder == PageKind.INFRASTRUCTURE.value or path in _NOTED_PAGES:
        body = exact_section_body(text, "Notes") or ""
        return {} if not body or _is_default_note(body) else {"Notes": body}
    return {WHOLE_PAGE: text}


def _is_elsewhere(text: str, path: str, commits: WikiCommits) -> bool:
    """Whether another page in the same folder has a text, for example because its function has a new name."""
    folder = path.rpartition("/")[0]
    files = (f"{folder}/{file.name}" for file in (commits.root / folder).glob("*.md")) if folder else ()
    return any(text in page_text(commits.file(name) or b"") for name in files if name != path)


class _OwnFiles:
    """The pages in the wiki that no side has recorded for a class or module.

    Somebody can have given one of them another name. Git can also have put a
    text into the file of a class, but this file gets its own page back.
    """

    def __init__(self, sides: Sides, misplaced: Mapping[str, str]):
        self.sides, self.commits, self.misplaced = sides, sides.commits, misplaced
        self.moved = {*misplaced.values()}  # Git has put them into another file, so nobody has removed them.

    @cached_property
    def _data(self) -> list[bytes]:
        recorded = {portable_path_key(page) for side in self.sides.all if side.state is not None for page in side.state.page_source_mappings}
        recorded |= {portable_path_key(page) for page in self.misplaced}
        names = (file.relative_to(self.commits.root).as_posix() for file in self.commits.root.rglob("*.md"))
        return [data for name in names if portable_path_key(name) not in recorded and (data := self.commits.file(name)) is not None]

    @cached_property
    def _texts(self) -> frozenset[str]:
        return frozenset(page_text(data).strip() for data in self._data)

    def has(self, text: str) -> bool:
        """Whether one of these files has exactly this text."""
        return text.strip() in self._texts

    def has_part(self, text: str) -> bool:
        """Whether one of these files has a whole text, maybe next to others."""
        return any(has_text(page_text(data), text) for data in self._data)

    def has_result(self, path: str) -> bool:
        """Whether one of these files has what Git has made of another one in a merge."""
        results = frozenset().union(*(self.commits.automatic(merge).result(path) for merge in self.sides.merges))
        return bool(results) and any(self.commits.is_stored_as(data, results) for data in self._data)


def _has_entry_point(text: str, state: SyncManifest | None, source_root: Path) -> bool:
    """Whether the function of a flow or workflow page still seems to be there. Otherwise, the page would only be in the way."""
    name = _ENTRY_POINT.search(text)
    owners = (state.page_source_mappings.get(page) for page in _MODULE_LINK.findall(text)) if state is not None else ()
    files = (source_root / owner.source_path for owner in owners if owner is not None)
    return name is not None and any(
        name[1].rpartition(".")[2] in file.read_text(encoding="utf-8", errors="replace") for file in files if file.is_file())


def lay_out(commits: WikiCommits, source_root: Path, source_selection: str | Path | None = None) -> Layout:
    """Give the wiki what all branches of the unfinished merges have."""
    layout = Layout()
    if commits.merges:
        source = layout.source = Source(source_root, resolve_source_selection(source_root, source_selection))
        sides = Sides(commits, commits.branches, commits.merges, source)
        taken, misplaced = _take_surfaces(sides, layout)
        _lay_out_files(sides, source_root, layout, misplaced)
        _lay_out_other_files(sides, layout)
        _lay_out_ledger(sides, layout)
        lay_out_pages(sides, source, layout)
        _name_unreadable_pages(sides, layout)
        _name_lost_edits(sides, layout)
        MergedSurfaces(sides, layout, taken).find()
        # A page that a branch has brought also gets the name that its index has for it.
        layout.contents |= {page: data for page in layout.origins.keys() - layout.contents.keys()
                            if commits.spelled(page) != page and (data := commits.file(page)) is not None}
        layout.renamed = {file for page, file in commits.here.items() if page in layout.contents or page in layout.leaving}
        layout.removed |= layout.renamed if commits.is_case_sensitive else set()
    return layout


@dataclass
class _Merged:
    """A file with the changes of the sides so far."""

    text: str | None
    side: Side | None  # The side that has exactly this version.
    dropped: list[Dropped] = field(default_factory=list)


def _lay_out_files(sides: Sides, source_root: Path, layout: Layout, misplaced: Mapping[str, str]) -> None:
    """Find what the merge has dropped from the files that belong to no class or module.

    Somebody can have taken a file, or all of them, from one side. A change that
    only another side has made comes back, also to a file that somebody has
    edited since then. The ``misplaced`` files get their own content back, and so
    do those that they have now.
    """
    commits, own_files, writers = sides.commits, _OwnFiles(sides, misplaced), WorkflowWriters(sides, layout.source)
    for path in sorted({path for side in sides.all for path in side.tree}):
        blobs = [side.tree.get(path) for side in sides.all]
        if path in layout.contents or len({*blobs}) == 1:
            continue
        now = commits.file(path)
        if path.startswith(FOLDERS) and any(side.state is not None and name in side.state.page_source_mappings for name in sides.names(path) for side in sides.all):
            # A page of a person can have given way to that of a class.
            for side in sides.all:
                text = page_text(commits.read_page(side.commit, path) or b"") if side.has_page_of_person(path) else ""
                if text and not has_text(page_text(now or b""), text) and not own_files.has_part(text):
                    layout.dropped.append(Dropped(path, (WHOLE_PAGE,), side.commit, path))
            continue
        if any(name != path and commits.is_one_file(name, path) for name in sides.names(path)):
            # Some systems only have one file for two names, so the other page can have replaced this one.
            for side in (side for side, blob in zip(sides.all, blobs) if blob is not None):
                text = page_text(commits.read_page(side.commit, path) or b"")
                if not has_text(page_text(now or b""), text) and not own_files.has_part(text) and (own := _own_texts(path, text)):
                    layout.dropped.append(Dropped(path, tuple(own), side.commit, path))
            continue
        if now is None and own_files.has_result(path):
            continue  # Somebody has given it another name.
        if now is None and commits.is_changed_later(path):
            # Somebody has moved or removed the file since then, and has only seen one of its versions.
            seen = next((page_text(edit.before) for edit in commits.edits(path) if edit.before is not None and edit.after is None), "")
            for side, blob in zip(sides.all, blobs):
                if blob is None or blob in [commits.recorded_pages(commit).get(path) for commit in side.branch.earlier or sides.all[1].branch.earlier]:
                    continue
                text = page_text(commits.read_page(side.commit, path) or b"")
                if text.strip() != seen.strip() and not own_files.has(text) and (own := _own_texts(path, text)):
                    layout.dropped.append(Dropped(path, tuple(own), side.commit, path))
            continue
        is_edited = now is not None and (commits.is_changed_later(path) or not any(
            commits.has_version(path, blob) for blob in blobs) and commits.is_made_by_git(path, now) is not True)
        others = writers.others(path, page_text(now) if now is not None else None)
        merged = _merged_file(sides, path, page_text(now) if now is not None and is_edited else None, own_files, others)
        layout.dropped += merged.dropped
        if merged.text is None:
            continue
        if now is not None and not is_edited and any(
                has_text(page_text(now), text) for number in others for text in _own_texts(path, page_text(commits.read_page(sides.all[number].commit, path) or b"")).values()):
            layout.contents[path] = merged.text.encode("utf-8")  # Git has put a text about another function here, without a conflict.
            continue
        if now is not None:
            # Only the texts of people count on a page that a sync writes anew.
            wanted, known = (_with_texts(path, version, page_text(now)) for version in (merged.text, page_text(now)))
            if wanted is not None and known is not None:
                if wanted != known:
                    layout.contents[path] = wanted.encode("utf-8")
                continue
            if merged.text.strip() == page_text(now).strip():
                continue
        if now is None and own_files.has(merged.text):
            continue  # Somebody has given it another name.
        if merged.side is not None:
            # Nobody has to combine anything. A sync writes a page anew if a person has written nothing on it.
            own = _own_texts(path, merged.text)
            if not own or "Behavior" in own and not _has_entry_point(merged.text, merged.side.state, source_root):
                continue
            # Two people can have written pages whose names only differ in case. Then only one of them can come back.
            is_crowded = (path.startswith(FOLDERS) or not commits.is_case_sensitive) and any(
                name != path and (name in layout.contents or commits.file(name) is not None) for name in sides.names(path))
            if now is None and (is_crowded or path not in own_files.moved and sides.is_dropped(path, merged.side)):
                layout.dropped.append(Dropped(path, tuple(own), merged.side.commit, path))
                continue
        exact = commits.read_page(merged.side.commit, path) if merged.side is not None else None
        layout.contents[path] = exact if exact is not None else merged.text.encode("utf-8")


def _lay_out_other_files(sides: Sides, layout: Layout) -> None:
    """Bring back the pictures and other files that belong to the guides of any side. Nobody can combine two versions of them."""
    commits = sides.commits
    names = {name for side in sides.all for name in commits.files(side.commit) if not name.endswith(".md") and not any(
        part.startswith(".") for part in name.split("/"))}
    for name in sorted(names):
        versions = [commits.files(side.commit).get(name) for side in sides.all]
        now = next((version for version in versions if commits.has_version(name, version)), "")
        if len({*versions}) == 1 or now == "" or commits.is_changed_later(name):
            continue  # Somebody has replaced it since the merge.
        merged, writer = versions[0], sides.all[0]
        for side, version in zip(sides.all[1:], versions[1:]):
            earlier = [commits.files(commit).get(name) for commit in side.branch.earlier]
            if version in (*earlier, merged):
                continue
            if merged not in earlier:
                kept, lost = (side, writer) if now == version else (writer, side)
                if commits.files(lost.commit).get(name) is not None:
                    layout.dropped.append(Dropped(name, (_WHOLE_FILE,), lost.commit, name))
                if kept is writer:
                    continue
            merged, writer = version, side
        if merged is None or merged == now or (data := commits.read(writer.commit, name)) is None:
            continue
        if now is None and sides.is_dropped(name, writer):
            layout.dropped.append(Dropped(name, (_WHOLE_FILE,), writer.commit, name))
        else:
            layout.contents[name] = data


def _name_unreadable_pages(sides: Sides, layout: Layout) -> None:
    """Name the pages of a branch whose index nobody can read, for example because it comes from a later version of this program."""
    commits = sides.commits
    for side in sides.all:
        for path in sorted(side.tree) if side.state is None else ():
            earlier = side.branch.earlier or sides.all[1].branch.earlier
            if not path.startswith(FOLDERS) or side.tree[path] in [commits.recorded_pages(commit).get(path) for commit in earlier]:
                continue
            text, now = page_text(commits.read_page(side.commit, path) or b""), page_text(layout.contents.get(path) or commits.file(path) or b"")
            base = next((page_text(data) for commit in earlier if (data := commits.read_page(commit, path)) is not None), "")
            known = own_texts(base, TABLES[page_scope(path)], {})
            parts = dict.fromkeys(key[0] for key, own in own_texts(text, TABLES[page_scope(path)], {}).items() if own != known.get(key) and not has_text(now, own, known.get(key)))
            if parts:
                layout.dropped.append(Dropped(path, tuple(parts), side.commit, path))


def _name_lost_edits(sides: Sides, layout: Layout) -> None:
    """Name what somebody has written after a merge, if a later one has dropped it, or somebody has taken the wiki of a branch then."""
    commits = sides.commits

    def content(path: str) -> bytes | None:
        return layout.contents.get(path) or (commits.file(path) if path not in layout.leaving else None)

    for path in commits.edited_files():
        if any(part.startswith(".") for part in path.split("/")):
            continue
        edits, own = sides.edits(path), [*commits.edits(path)]
        versions = [version for page in sides.at(path) for version in page.versions] if path.startswith(FOLDERS) else []
        generated = [row for version in versions for row in version.generated()] or [*_generated_before(commits, path, own)]
        known = known_texts(generated)

        def texts(data: bytes | None, is_page: bool = bool(versions or generated), known: Mapping[str, Any] = known, path: str = path) -> dict[Key, str]:
            if data is None:
                return {}
            if is_page:
                return own_texts(page_text(data), TABLES[page_scope(path)], known)
            return {(name, ""): text for name, text in _own_texts(path, page_text(data)).items()} if path.endswith(".md") else {(_WHOLE_FILE, ""): sha256_bytes(data)}

        # The page can have another name now, or a file of its own next to another version.
        having = {(sides.all[version.side].commit, version.path) for version in versions}
        places = dict.fromkeys((path, *(version.path for version in versions), *(
            place for place, origin in layout.origins.items() if (origin.commit, origin.page) in having)))
        here = {place: data for place in places if (data := content(place)) is not None}
        rows = [(texts(edit.before), texts(edit.after)) for edit in edits]
        for number, (edit, (before, after)) in enumerate(zip(own, rows)):
            # Somebody can write a text again that they have taken out before, so only later edits count.
            replaced = {(key, text) for old, new in (*rows[:number], *rows[len(own):]) for key, text in old.items() if new.get(key) != text}
            lost = dict.fromkeys(key[0] for key, text in after.items() if before.get(key) != text and (key, text) not in replaced and not any(
                texts(data).get(key) == text or path.endswith(".md") and has_text(page_text(data), text, before.get(key)) for data in here.values()))
            if lost and edit.commit is not None:
                layout.dropped.append(Dropped(next(iter(here), path), tuple(lost), edit.commit, path))


def _generated_before(commits: WikiCommits, path: str, edits: Iterable[Edit]) -> Iterator[Mapping[str, Any]]:
    """Yield what an earlier sync has written on a page that none of the branches has any more."""
    for found in dict.fromkeys(page_declaration(path, edit.after or edit.before or b"") for edit in edits) if path.startswith(FOLDERS) else ():
        state = commits.state_with_page(path, *found) if found is not None else None
        texts = recorded_texts(state, state.page_source_mappings[path]) if state is not None else None
        if texts and (shown := shown_semantics(texts)):
            yield shown


def _with_texts(path: str, version: str, page: str) -> str | None:
    """Put what people have written in a version of a file on another one. Return nothing for a page that only people write."""
    combined = combine_file(path, Versions(version, version), page)
    return combined.text if combined is not None else None


def _merged_file(sides: Sides, path: str, edited: str | None, own_files: _OwnFiles, without: Collection[int] = ()) -> _Merged:
    """Combine all versions of a file, or bring those to an ``edited`` one that have not reached it yet.

    Leave out the sides ``without`` a text for it. At the end, the sync names what they have written.
    """
    commits = sides.commits

    def read(commit: str) -> str | None:
        return page_text(data) if (data := commits.read_page(commit, path)) is not None else None

    def before(side: Side) -> list[str | None]:
        return [*map(read, side.branch.earlier or sides.all[1].branch.earlier)] or [None]

    def has_reached(side: Side, now: str) -> bool:
        """Whether the edited file has anything that only this side has written, or somebody has removed this again. Name what it lacks then."""
        if path == "log.md" or (text := read(side.commit)) is None:
            return False
        known = [_own_texts(path, earlier or "") for earlier in before(side)]
        texts = {name: (own, next((parts[name] for parts in known if name in parts), "")) for name, own in _own_texts(path, text).items()}
        others = [version for other in sides.all if other is not side and (version := read(other.commit)) is not None]
        removed = {name for edit in commits.edits(path) for name, row in texts.items()
                   if has_own_line(page_text(edit.before or b""), *row, others) and not has_own_line(page_text(edit.after or b""), *row, others)}
        if not removed and not any(has_own_line(now, *row, others) for row in texts.values()):
            return False
        if missing := tuple(name for name, (own, base) in texts.items() if own != base and name not in removed and not has_text(now, own, base)):
            merged.dropped.append(Dropped(path, missing, side.commit, path))
        return True

    after, rows = [page_text(data) for data in sides.after_merges(path)], list[tuple[int, tuple[str, ...]]]()
    others = [side for side in sides.all if side.number not in without]
    if edited is not None:
        merged, losses = _Merged(edited, None), Losses(None)
        others = [side for side in others if not has_reached(side, edited)]
        for side in (side for side in sides.all if side.number in without and not has_reached(side, edited)):
            earlier = [_own_texts(path, text or "") for text in before(side)]
            own = _own_texts(path, read(side.commit) or "")
            rows.append((side.number, tuple(name for name, text in own.items() if all(text != texts.get(name) for texts in earlier))))
    elif others:
        first, *others = others
        merged, losses = _Merged(read(first.commit), first), Losses(first.number)
    else:
        return _Merged(None, None)
    for side in others:
        text, earlier = read(side.commit), before(side)
        if text in earlier or text == merged.text:
            continue
        if merged.text in earlier:
            merged.text, merged.side = text, side
            losses.start(side.number)
        elif merged.text is None or text is None:
            # One of both has removed the file. Only the wiki can tell what somebody has decided.
            is_taken = commits.has_version(path, side.tree.get(path)) if path not in own_files.moved else text is not None
            lost, loser = (merged.text, merged.side) if is_taken else (text, side)
            if lost is not None and loser is not None:
                rows.append((loser.number, tuple(_own_texts(path, lost))))
            if is_taken:
                merged.text, merged.side = text, side
                losses.start(side.number)
        else:
            files, chosen = Versions(merged.text, text, earlier[0]), [*after, merged.text]
            combined = combine_file(path, files, merged.text, chosen) or combine_whole(files, chosen)
            losses.follow(combined, side.number)
            merged.text, merged.side = combined.text, None
    for number, names in (*rows, *losses.rows()):
        texts = _own_texts(path, read(sides.all[number].commit) or "")
        # The function of a flow can have a new name, and then its text is on another page.
        if names := tuple(name for name in names if name not in texts or not (
                own_files.has_part(texts[name]) if name == WHOLE_PAGE else _is_elsewhere(texts[name], path, commits))):
            merged.dropped.append(Dropped(path, names, sides.all[number].commit, path))
    return merged


def _take_surfaces(sides: Sides, layout: Layout) -> tuple[set[str], dict[str, str]]:
    """Give workflow and flow pages their right content if somebody has taken them from another name.

    If one branch renames a function and the other one writes about it, Git
    compares their pages. The version of the second branch still describes the
    code under its old name. So only the text of a person stays from it. Return
    these pages, and those where Git has put a page that a person has created,
    each with the name of that page.
    """
    commits, taken_pages, misplaced = sides.commits, set[str](), dict[str, str]()
    for kind in (PageKind.WORKFLOWS, PageKind.FLOWS):
        for file in sorted((commits.root / kind.value).glob("*.md")):
            path = f"{kind.value}/{file.name}"
            owners = [side for side in sides.all if path in side.tree]
            data = commits.file(path)
            if not owners or len(owners) == len(sides.all) or data is None:
                continue
            taken = {blob: name for side in sides.all if side not in owners for name, blob in side.tree.items() if name.startswith(f"{kind.value}/")}
            if not taken or not commits.is_stored_as(data, taken.keys()) or (own := commits.read(owners[0].commit, path)) is None:
                continue
            former = next(name for blob, name in taken.items() if commits.is_stored_as(data, {blob}))
            text, page = page_text(data), page_text(own)
            if WHOLE_PAGE in _own_texts(former, text):
                layout.contents[path] = own
                misplaced[path] = former
                continue
            if WorkflowWriters(sides, layout.source).others(path, page, former):
                layout.contents[path] = own  # Git takes similar pages for each other. At the end, the sync names the text.
                continue
            combined = combine_section(Versions(text, text), page, "Behavior", _is_neutral(kind)).text
            layout.contents[path] = combined.encode("utf-8")
            taken_pages.add(path)
            # What the first branch has written under the new name gives way to it.
            earlier = (commits.read_page(commit, former) for commit in owners[0].branch.earlier or sides.all[1].branch.earlier)
            written = _own_texts(path, page).get("Behavior")
            if written and not any(has_text(version, written) for version in (combined, *(page_text(before) for before in earlier if before is not None))):
                layout.dropped.append(Dropped(path, ("Behavior",), owners[0].commit, path))
    return taken_pages, misplaced


def _lay_out_ledger(sides: Sides, layout: Layout) -> None:
    """Give the wiki the ledger of all sides, if it has the one of a single side."""
    name, commits = DEFAULT_LAYOUT.governance, sides.commits
    now, ledgers = commits.file(name), {side.number: commits.read(side.commit, name) for side in sides.all}
    before = {side.number: commits.read(side.branch.base, name) if side.branch.base is not None else None for side in sides.all}
    if len({*ledgers.values()}) == 1 or not any(is_same_text(now, version) for version in (*ledgers.values(), *before.values())):
        return
    # The index refers to the ledger of its side.
    kept, merged = sides.kept, ledgers[sides.kept.number]
    for side in sides.in_order[1:]:
        other, earlier = ledgers[side.number], before[max(side.number, kept.number)]
        if other in (merged, earlier):
            continue
        if merged == earlier:
            merged = other
            continue
        combined = combine_ledgers(merged, other, earlier) if merged is not None and other is not None else None
        if combined is not None:
            merged = combined.encode("utf-8")
        elif other is not None:
            # They contradict each other. The index only fits its own one.
            layout.dropped.append(Dropped(name, ("decisions",), side.commit, name))
    if merged is not None and merged != now:
        layout.contents[name] = merged


def combine_ledgers(ours: bytes, theirs: bytes, base: bytes | None) -> str | None:
    """Return a ledger with what both branches have added, unless they contradict each other.

    The index of the wiki belongs to the first one. Each branch gives an
    identity to a page that is new there. If both have the same new page, one of
    the two goes, as long as nothing refers to it.
    """
    mine: dict[str, Any]
    other: dict[str, Any]
    before: dict[str, Any]
    try:
        mine, other, before = (GovernanceLedger.from_payload(json.loads(data)).to_payload() if data is not None else {} for data in (ours, theirs, base))
    except (GovernanceError, TypeError, ValueError):
        return None
    decisions = ("aliases", "lifecycle_events", "review_events")
    if mine["bundle_id"] != other["bundle_id"]:
        # Each branch has started a ledger. That of the other one can go as long as nobody has decided anything there.
        if before or any(other.get(group) for group in decisions):
            return None
        return GovernanceLedger.from_payload(mine).to_bytes().decode("utf-8")
    result = dict(mine)
    for group in ("concepts", *decisions):
        left, right, earlier = (dict(state.get(group) or {}) for state in (mine, other, before))
        merged = {}
        for key in left.keys() | right.keys():
            values = left.get(key), right.get(key), earlier.get(key)
            if values[0] != values[1] and values[2] not in values[:2]:
                return None
            if (value := values[1] if values[0] == values[2] else values[0]) is not None:
                merged[key] = value
        result[group] = merged
    concepts = result["concepts"]
    used = json.dumps([result[group] for group in decisions])
    holders: dict[str, str] = {}
    for uid in sorted(concepts, key=lambda uid: (uid not in before.get("concepts", {}), uid not in mine["concepts"], uid)):
        first = holders.setdefault(concepts[uid]["natural_key"], uid)
        if first != uid and uid in used:
            return None
    result["concepts"] = {uid: concept for uid, concept in concepts.items() if holders[concept["natural_key"]] == uid}
    try:
        return GovernanceLedger.from_payload(result).to_bytes().decode("utf-8")
    except (GovernanceError, TypeError, ValueError):
        return None


# Files in conflict


class ConflictResolver:
    """Combine the files in conflict for the current source, as far as nobody has to decide."""

    def __init__(self, commits: WikiCommits, inventory: dict[str, dict], kept: SyncManifest | None, source: Source | None = None):
        self.commits, self.inventory, self.source = commits, inventory, source
        self.merge = commits.operation or next(iter(commits.merges), None)
        branches = (Branch(self.merge.ours), Branch(self.merge.theirs, self.merge.earlier, self.merge)) if self.merge is not None else ()
        self.both = Sides(commits, branches, [self.merge], source) if self.merge is not None else None
        self.manifests = [*([kept] if kept is not None else []), *(self.both.states() if self.both is not None else [])]
        # The page of the side whose index stays fits it best.
        states = [side.state for side in self.both.all] if self.both is not None else []
        self.keeps_theirs = kept is not None and len(states) == 2 and kept == states[1] and kept != states[0]

    def resolve(self, path: str, fresh: str | None = None) -> Resolution | None:
        """Combine both versions of a file. Return nothing if it can only be generated anew.

        ``fresh`` is the generated page of the current source, if there is one.
        """
        data = self.commits.file(path) or b""
        if self.both is not None and self.both.at(path) and any(side.has_page_of_person(path) for side in self.both.all):
            return Resolution(reason="a person has created a page in one branch, and a class or file of the other one has a page with this name. "
                                     "Keep the generated page here, and save the other one under a name that is free")
        automatic = self.commits.automatic(self.merge) if self.merge is not None else None
        if self.merge is not None and automatic is not None and (self.commits.is_stored_as(data, automatic.result(path)) or automatic.is_open(path, page_text(data))):
            if path.startswith(FOLDERS) and (known := self._recorded(path)) is not None:
                return known
            # Both versions are in the commits, without any line of another file.
            ours, theirs = (self.commits.read(commit, path) for commit in self.merge.sides)
            before = self.commits.read(self.merge.base, path) if self.merge.base is not None else None
            only = ours if theirs is None else theirs if ours is None else None
            if path.startswith(FOLDERS) and only is not None and (taken := self._page_of(path, page_text(only))) is not None:
                return taken  # The other version in the conflict has another name in its branch.
            if ours is not None and theirs is not None:
                files = Versions(page_text(ours), page_text(theirs), page_text(before) if before is not None else None)
                return self._page_of(path, files.theirs if self.keeps_theirs else files.ours) if self._is_mixed(path, files) else self._combined(path, files, fresh)
        # Somebody has already decided about a part of it, so only the rest counts.
        text, before = page_text(data), self.commits.version(path, 1)
        files = versions(text, page_text(before) if before is not None else None)
        if files is None or has_stray_mark(text):
            return Resolution(reason="only a part of the marks of a conflict is left, so remove it by hand")
        if self._is_mixed(path, files):
            return (self._recorded(path) if self.both is not None and not self.both.has_new_lines(path, data) else None) or Resolution(
                reason="Git has mixed the pages of two classes or files. Keep the version of one of them, and the next sync gives the other one its place")
        return self._combined(path, files, fresh)

    @staticmethod
    def _page_of(path: str, text: str) -> Resolution | None:
        """Take a page as it is, if it is one of a class or module."""
        found = described_declaration(text, page_scope(path))
        return Resolution(text, f"took the page of {found[0]}, and the next sync gives every other one its place") if found is not None else None

    def _is_mixed(self, path: str, files: Versions) -> bool:
        """Whether a conflict has the pages of different classes or files. Git takes similar pages for each other."""
        if not path.startswith(FOLDERS):
            return False
        named = {described_declaration(text, page_scope(path)) for text in (files.ours, files.theirs)}
        if None in named:
            return False
        # The class can also have moved in one branch.
        recorded = [{version.declaration for version in page.versions} for page in (self.both.at(path) if self.both is not None else [])]
        return len(named) > 1 and named not in recorded or bool(recorded) and not any(named <= known for known in recorded)

    def _recorded(self, path: str) -> Resolution | None:
        """Combine the page of a class or module, if a side has recorded it."""
        both = self.both
        assert both is not None
        sides = both.all[::-1] if self.keeps_theirs else both.all
        version = next((version for side in sides if (version := side.version(path)) is not None), None)
        if version is None:
            return None
        page = both.page(version)
        other = next(iter(page.others(version)), None)
        current = [version for version in page.versions if not version.text.startswith(FORMER)]
        if len(current) == 1 < len(page.versions) and current[0].path == path:
            return self._page_of(path, current[0].text)  # The next sync knows what to take from the history page.
        if other is not None and all(map(page.is_changed, page.versions)) and (other.path == path or self.commits.file(other.path) is None):
            return self._combined(path, page.texts(), None, page=version.text)
        # The rest of the conflict comes from the page of another class. The next sync gives that one its own place.
        best = other if other is not None and other.path == path and not page.is_changed(version) else version
        return self._page_of(path, best.text)

    def _combined(self, path: str, files: Versions, fresh: str | None, page: str | None = None) -> Resolution | None:
        page = page if page is not None else files.theirs if self.keeps_theirs else files.ours
        if path.startswith(FOLDERS):
            scope = page_scope(path)
            named = [described_declaration(text, scope) for text in (files.ours, files.theirs)]
            if None in named:
                return Resolution(reason="only one branch has a generated page with this name") if any(named) else None
            found = [item for item in named if item is not None]
            current = next((item for item in found if self._is_current(item)), found[0])
            combined = combine_described(files, page, self._generated(path, current), TABLES[scope], self._known({*found}))
            if combined is None:
                return Resolution(reason="the page of a former class or module has texts of both branches")
        else:
            if (path == "index.md" or path in _NOTED_PAGES or path.startswith(f"{PageKind.INFRASTRUCTURE.value}/")) and not any(
                    line.startswith("# ") for text in (files.ours, files.theirs) for line in text.split("\n")):
                return None  # This is no page at all.
            page = fresh if fresh is not None else page
            others = WorkflowWriters(self.both, self.source).others(path, page) if self.both is not None else set()
            if others:
                # What a branch has written about another function stays in its commit, and the next sync names it.
                own = files.ours if others == {1} else files.theirs if others == {0} else page
                files = Versions(own, own, files.base)
            combined = combine_file(path, files, page, generated=fresh)
            if combined is None:
                return Resolution(reason="only a person can combine such a page")
        reason = f"both branches have changed the same text: {', '.join(combined.undecided)}" if combined.undecided else None
        return Resolution(combined.text, "combined the texts of both branches", reason)

    @cached_property
    def modules(self) -> Mapping[str, str]:
        return build_module_page_map(self.inventory)

    @cached_property
    def entities(self) -> Mapping[tuple[str, str, int], str]:
        return build_entity_occurrence_page_map(self.inventory, self.modules)

    def _classes(self, source: str, name: str | None) -> list[dict]:
        return [record for record in self.inventory.get(source, {}).get("classes", ()) if record["name"] == name]

    def _is_current(self, declaration: Declaration) -> bool:
        source, name = declaration
        return source in self.inventory and (name is None or bool(self._classes(source, name)))

    def _generated(self, path: str, declaration: Declaration) -> str | None:
        """Return the page that the current source generates for a class or module, if it is still there."""
        source, name = declaration
        owners = (manifest.page_source_mappings.get(path) for manifest in self.manifests)
        number = next((int(owner.occurrence or 1) for owner in owners if owner is not None and (owner.source_path, owner.entity_name) == (source, name)), 1)
        owner = ManifestPageSource("module", source) if name is None else ManifestPageSource("entity", source, name, number)
        return generated_page(owner, inventory=self.inventory, modules=self.modules, entities=self.entities)

    def _known(self, declarations: set[Declaration]) -> dict[str, Any]:
        """Collect what a sync of any side has written for these classes or modules, the current source first."""
        recorded: list[Mapping | None] = []
        for source, name in sorted(declarations, key=lambda item: (not self._is_current(item), str(item))):
            if name is None:
                states = [generated_semantics_for_file(source, self.inventory[source])] if source in self.inventory else []
                states += [manifest.sources.get(source, {}).get("generated_semantics") or {} for manifest in self.manifests]
                recorded += [state.get("module") for state in states]
                continue
            recorded += [generated_semantics_for_file(source, {"classes": [record]})["entities"][name] for record in self._classes(source, name)]
            for manifest in self.manifests:
                highest = max((int(owner.occurrence or 1) for owner in manifest.page_source_mappings.values()
                               if (owner.source_path, owner.entity_name) == (source, name)), default=1)
                recorded += [historical_entity_semantics(manifest, ManifestPageSource("entity", source, name, number))
                             for number in range(1, highest + 1)]
        return known_texts(shown_semantics(semantics) for semantics in recorded)


def is_in_conflict(data: bytes, everywhere: bool) -> bool:
    """Whether a file has conflict marks, also if only some of them are left. A picture has none."""
    if b"<<<<<<<" not in data and b">>>>>>>" not in data:
        return False
    text = page_text(data)
    return has_open_conflict(text, everywhere) or has_stray_mark(text)


__all__ = ["ConflictResolver", "KeptState", "Resolution", "combine_file", "combine_ledgers", "is_in_conflict", "lay_out", "listed", "open_source_conflicts", "state_to_keep"]

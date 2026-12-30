"""Pages that a merged branch has brought into a wiki.

After a merge, a wiki holds the pages of two branches, but the manifest of only
one. Each side knows its own pages exactly, so each of them is followed into the
current source on its own. A page of the other branch then continues with its
class or module, unless this has a page already.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Set
from copy import deepcopy
from dataclasses import dataclass, field, replace
from itertools import count
from pathlib import Path

from llm_wiki_engine.contracts import SECTION_OWNERSHIP_EXTENSION_KEY
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_evidence import sha256_bytes
from llm_wiki_engine.knowledge_storage import MAX_EXPANDED_BYTES
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.markdown_sections import WrittenTexts, normalize_markdown
from llm_wiki_engine.source_retirement import (
    SOURCE_MEMBER_REMOVED_HEADER, retired_entity_mappings, retired_entity_semantics, with_entity_retirement_state,
)
from llm_wiki_engine.sync_manifest import (
    EVIDENCE_NOT_RECORDED, TOMBSTONE_SOURCE_MISSING, TOMBSTONE_UNKNOWN_PROVENANCE, ManifestEvidenceBaseline, ManifestPageSource, ManifestTombstone,
    SyncManifest, _infer_language_from_path,
)
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path

from .bootstrap_runtime import shown_semantics
from .described_pages import (
    FORMER, TABLES, Declaration, current_texts, declaration, described_declaration, page_scope, page_text, recorded_rows, recorded_texts,
    without_notice,
)
from .merge_conflicts import Combined, Losses, Versions, combine_described, has_own_text, known_texts
from .merged_pages import Dropped, Layout, page_before
from .page_custody import MergedPages, are_unrelated
from .sync_transitions import _inspected_pages, _prior_ownership
from .wiki_commits import EARLIER_EDITS, WikiCommits, is_about

_ANOTHER_CONTENT = sha256_bytes(b"llm-wiki/unrecorded-source")  # No file has this hash, so its pages are written anew.

Origins = Mapping[ManifestPageSource, ManifestPageSource]  # current declarations with the recorded ones they continue


@dataclass(frozen=True)
class _Found:
    """A page that the manifest does not know, or that belongs to something else than it says."""

    path: str
    declaration: Declaration
    text: str
    data: bytes = field(repr=False)

    @property
    def former(self) -> bool:
        return self.text.startswith(FORMER)

    @property
    def scope(self) -> str:
        return page_scope(self.path)


@dataclass(frozen=True)
class _Record:
    """What a merged branch has recorded about a page."""

    manifest: SyncManifest
    page: str  # Its name there.
    base: str | None = None  # The commit from before the sides of a merge.
    order: int = 0  # When its branch comes to those before it.
    is_side: bool = False  # Whether an unfinished merge has brought it.
    gone: SyncManifest | None = field(default=None, repr=False)  # The state of a side that has seen its class or file go.
    sides: tuple[tuple[SyncManifest, str], ...] = field(default=(), repr=False)  # The states of all sides that have it, with its names there.

    @property
    def owner(self) -> ManifestPageSource:
        return self.manifest.page_source_mappings[self.page]

    @property
    def tombstone(self) -> ManifestTombstone:
        """Return the evidence for the content of the page, as if its declaration were gone."""
        baseline = self.manifest.evidence_baselines.get(self.page)
        if baseline is not None and baseline.basis is not None and baseline.is_known:
            return ManifestTombstone(TOMBSTONE_SOURCE_MISSING, last_valid_basis=baseline.basis)
        return self.manifest.tombstones.get(self.page, _UNKNOWN)


_UNKNOWN = ManifestTombstone(TOMBSTONE_UNKNOWN_PROVENANCE, unknown_reason=EVIDENCE_NOT_RECORDED)


@dataclass(frozen=True)
class _Part:
    """What one branch has on the page of a class or module."""

    order: int  # When a sync has to add it.
    file: str
    text: str = field(repr=False)
    before: str | None = field(repr=False)  # The text from before this branch and those that come first.


def _in_order(path: str) -> tuple[str, int, str]:
    """Sort ``Box_10`` behind ``Box_2``, as the definitions of a class are numbered."""
    stem, _, number = Path(path).stem.rpartition("_")
    return (stem, int(number), path) if stem and number.isdecimal() else (Path(path).stem, 1, path)


def _recorded_hashes(artifacts) -> Mapping[str, str]:
    """Return the hash that every page had after the last sync, also of those that belong to a person."""
    if artifacts is None:
        return {}
    knowledge = artifacts.knowledge
    pages = {concept.locator: concept.document.canonical_path for concept in knowledge.concepts}
    rows = knowledge.extensions.get(SECTION_OWNERSHIP_EXTENSION_KEY, {}).get("pages", ())
    return {pages[row["page_locator"]]: row["source_hash"] for row in rows if row["page_locator"] in pages}


class _Search:
    """Find the pages of other branches, and the current declaration of each."""

    def __init__(self, wiki_dir: Path, manifest: SyncManifest, inventory: Mapping[str, Mapping], commits: WikiCommits, layout: Layout,
                 trace: Callable[[SyncManifest], Origins], files: Mapping[str, str]):
        self.wiki_dir, self.manifest, self.inventory, self.commits, self.trace = wiki_dir, manifest, inventory, commits, trace
        self.layout, self.files = layout, files
        self.others = commits.other_states()
        # Our manifest loses a page if its source leaves the selection. The sync has written its texts all the same.
        self.complete = [state for branch in commits.branches if commits.has_state(branch.commit) and (state := commits.manifest(branch.commit)) is not None
                         and not state.page_source_mappings.keys() <= manifest.page_source_mappings.keys()][:1]
        self.claims = _prior_ownership(manifest).claims
        self._traced: dict[int, tuple[Origins, Origins]] = {}
        self._records: dict[str, _Record | None] = {}
        origins, _ = self._followed(manifest)
        self.origins = {current: origin for current, origin in origins.items() if not self._is_known_to_be_gone(current, origin)}
        self.current = {origin: current for current, origin in self.origins.items()}

    def definitions(self, found: Declaration) -> list[ManifestPageSource]:
        source, name = found
        if source not in self.inventory:
            return []
        if name is None:
            return [ManifestPageSource("module", source)]
        number = sum(str(record["name"]) == name for record in self.inventory[source].get("classes", ()))
        return [ManifestPageSource("entity", source, name, n + 1) for n in range(number)]

    def _followed(self, manifest: SyncManifest) -> tuple[Origins, Origins]:
        """Return the recorded declarations of the current ones, and the other way round."""
        if id(manifest) not in self._traced:
            origins, source = self.trace(manifest), self.layout.source
            if source is not None:
                origins = {owner: origin for owner, origin in origins.items() if source.can_continue(origin, owner)}
            self._traced[id(manifest)] = origins, {origin: owner for owner, origin in origins.items()}
        return self._traced[id(manifest)]

    def _is_known_to_be_gone(self, current: ManifestPageSource, origin: ManifestPageSource) -> bool:
        """Whether another side has seen the class or file of our page go, or has the current one next to it. Then a similar one is not the same."""
        if declaration(current) == declaration(origin):
            return False
        pages = (path for path, owner in self.manifest.page_source_mappings.items() if owner == origin and path in self.layout.origins)
        return any((record := self.own_record(path)) is not None and (record.gone is not None or self._is_next_to_it(record, current)) for path in pages)

    def own_record(self, path: str) -> _Record | None:
        """Return what our manifest has recorded about the page in a file, if a merge has brought another version of it."""
        return next((record for record in self._records_of(path) if record.manifest is self.manifest), None) if path in self.layout.origins else None

    def continued(self, record: _Record) -> ManifestPageSource | None:
        """Return the current declaration that continues a page of another branch."""
        current = self._followed(record.manifest)[1].get(record.owner)
        if current is not None and self._is_next_to_it(record, current):
            return None
        if current is None or record.gone is None:
            return current
        # The side that has seen it go also knows what has come after it. So it can only be back at its own place, next to that.
        named = declaration(current)
        later = sum(declaration(owner) == named for path, owner in record.gone.page_source_mappings.items() if path not in record.gone.tombstones)
        return current if named == declaration(record.owner) and later < len(self.definitions(named)) else None

    def _is_next_to_it(self, record: _Record, current: ManifestPageSource) -> bool:
        """Whether a branch has the current class next to this one, which is as before there. Then both only have the same name."""
        before = self.commits.manifest(record.base) if record.base is not None else None
        if before is None or declaration(current) == declaration(record.owner):
            return False
        for manifest, page in record.sides:
            owner = manifest.page_source_mappings[page]
            name = page_before(page, manifest, owner, before) if page not in manifest.tombstones and declaration(owner) != declaration(current) else None
            texts = recorded_texts(before, before.page_source_mappings[name]) if name is not None else None
            if texts is not None and texts == recorded_texts(manifest, owner) and any(
                    declaration(other) == declaration(current) and path not in manifest.tombstones for path, other in manifest.page_source_mappings.items()):
                return True
        return False

    def other_texts(
        self, pages: Mapping[str, ManifestPageSource], files: Mapping[str, str], origins: Origins, hashes: Mapping[str, str],
    ) -> tuple[dict[str, tuple[Mapping, ...]], dict[str, tuple[WrittenTexts, ...]], frozenset[str]]:
        """Collect what any side of a merge has generated for each page or its class, also for each row of its tables.

        Return the files of those whose page has changed since our last sync as
        well. It can show such a text now, even if the file is the same.
        """
        result: dict[str, tuple[Mapping, ...]] = {}
        rows: dict[str, tuple[WrittenTexts, ...]] = {}
        current = {**self.current, **{recorded: owner for owner, recorded in origins.items()}}
        bases = dict.fromkeys(base for _, _, base in self.others if base is not None)
        states = [*self.complete, *(manifest for _, manifest, _ in self.others), *(state for base in bases if (state := self.commits.manifest(base)) is not None)]
        for manifest in (self.manifest, *states) if self.others else ():
            retired, theirs = retired_entity_semantics(manifest), self._followed(manifest)[0]
            for path, owner in pages.items():
                known = {manifest.page_source_mappings.get(path), manifest.page_source_mappings.get(files.get(path, path)),
                         theirs.get(current[owner]) if owner in current else owner} - {None}
                owners = [other for other in known if other is not None and other.scope == owner.scope]
                texts = (recorded_texts(manifest, other, retired) for other in owners)
                rows[path] = (*rows.get(path, ()), *(recorded_rows(manifest, other, retired) for other in owners))
                result[path] = (*result.get(path, ()), *(item for item in texts if item is not None and item not in result.get(path, ())))
        changed = set()
        with StorageReadSession(self.wiki_dir).phase() as reader:
            for path, texts in result.items():
                file, now = self.files.get(portable_path_key(files.get(path, path))), current.get(pages[path])
                if now is None or file is None or sha256_bytes(data := reader.read(file, MAX_EXPANDED_BYTES)) == hashes.get(path):
                    continue
                if page_text(data).startswith(FORMER):
                    # The state of the branch that has given it up does not have its texts any more.
                    result[path] = texts = (*texts, *(item for item in self.earlier_texts(file) if item not in texts))
                # If another state has another version of the file, the page can have lines that do not fit any more.
                if len({manifest.sources.get(now.source_path, {}).get("hash") for manifest in (self.manifest, *(manifest for _, manifest, _ in self.others))}) > 1:
                    changed.add(now.source_path)
        return {path: texts for path, texts in result.items() if texts}, rows, frozenset(changed)

    def texts_of_others(self, current: ManifestPageSource) -> Iterator[Mapping]:
        """Yield what other branches have generated for a current class or module."""
        for manifest in (*self.complete, *(manifest for _, manifest, _ in self.others)):
            owner = self._followed(manifest)[0].get(current)
            if owner is not None and (texts := recorded_texts(manifest, owner)) is not None:
                yield texts

    def texts_of_sides(self, path: str) -> Iterator[Mapping]:
        """Yield what any branch has generated for the page in a file, also if it has been about another place there."""
        for record in self._records_of(path) if path in self.layout.origins else ():
            if (texts := recorded_texts(record.manifest, record.owner)) is not None:
                yield texts

    def order(self, found: _Found) -> int:
        record = self.record(found)
        return record.order if record is not None else 0

    def names(self) -> dict[str, ManifestPageSource]:
        """Return the names that other branches have given to the pages of current classes and modules."""
        return {path: current for _, manifest, _ in reversed(self.others) for path, owner in manifest.page_source_mappings.items()
                if (current := self._followed(manifest)[1].get(owner)) is not None}

    def earlier_texts(self, path: str) -> Iterator[Mapping]:
        """Yield what the last syncs that have written a page had generated for it."""
        origin = self.layout.origins.get(path)
        if origin is not None:
            path = origin.page
        for commit in self.commits.changes(path, EARLIER_EDITS, *([origin.commit] if origin is not None else [])):
            manifest = self.commits.manifest(commit)
            owner = manifest.page_source_mappings.get(path) if manifest is not None else None
            if manifest is not None and owner is not None and (texts := recorded_texts(manifest, owner)) is not None:
                yield texts

    def record(self, found: _Found) -> _Record | None:
        """Return what a branch has recorded about a page."""
        if found.path not in self._records:
            record = self._side_record(found)
            if record is None and portable_path_key(found.path) not in self.claims:
                manifest = self.commits.state_with_page(found.path, *found.declaration)
                record = _Record(manifest, found.path) if manifest is not None else None
            self._records[found.path] = record
        return self._records[found.path]

    def _side_record(self, found: _Found) -> _Record | None:
        """Return what a side of an unfinished merge has recorded about a page."""
        if found.path in self.layout.origins:
            # A page can be history on one side, while the other one still has its class or file, also at another place.
            return min(self._records_of(found.path), default=None, key=lambda record: (
                self.continued(record) is None, declaration(record.owner) != found.declaration))
        return next((_Record(manifest, found.path, base, order, True) for order, manifest, base in reversed(self.others)
                     if is_about(manifest.page_source_mappings.get(found.path), *found.declaration)), None)

    def _records_of(self, path: str) -> list[_Record]:
        """Return what both sides of a merge have recorded about the page in a file, first the side whose version it is."""
        origin = self.layout.origins[path]
        known = [(self.manifest if self.commits.has_state(commit) and page in self.manifest.page_source_mappings else manifest, page)
                 for commit, page in ((origin.commit, origin.page), *origin.others) if (manifest := self.commits.manifest(commit)) is not None]
        sides = [(manifest, page) for manifest, page in known if page in manifest.page_source_mappings]
        # A side can also have moved the class or file before, and then the other one has only seen its earlier place go.
        gone = {declaration(manifest.page_source_mappings[page]): manifest for manifest, page in reversed(sides) if page in manifest.tombstones}
        return [_Record(manifest, page, origin.base, origin.order, True, gone.get(declaration(manifest.page_source_mappings[page])), tuple(sides))
                for manifest, page in sides]

    def earlier(self, base: str | None, current: ManifestPageSource, *recorded: ManifestPageSource | None) -> tuple[str, ManifestPageSource] | None:
        """Return the page of a class or module before the two branches, where it can have had another name or place.

        ``recorded`` is what the branches call it. With the changes of both, the
        source can be too different from that time to follow it at once.
        """
        before = self.commits.manifest(base) if base is not None else None
        if before is None:
            return None
        pages = {owner: path for path, owner in before.page_source_mappings.items() if path not in before.tombstones}
        owners = (self._followed(before)[0].get(current), *recorded)
        return next(((pages[owner], owner) for owner in owners if owner in pages), None)

    def page(self, path: str, owner: ManifestPageSource) -> _Found | None:
        """Return a page of the wiki as one of this class or module."""
        file = self.files[portable_path_key(path)]
        with StorageReadSession(self.wiki_dir).phase() as reader:
            data = reader.read(file, MAX_EXPANDED_BYTES)
        try:
            return _Found(file, declaration(owner), normalize_markdown(decode_markdown_bytes(data)), data)
        except UnicodeDecodeError:
            return None

    def _is_ours(self, found: _Found, owners: set[ManifestPageSource]) -> bool:
        """Whether a page still belongs to its recorded owner, although it has changed."""
        record = self._side_record(found)
        if record is not None and record.manifest is not self.manifest:
            # Pages of a class that a file defines several times look alike, so the commits decide.
            if found.path in self.layout.origins:
                return False
            if found.path in self.manifest.tombstones and self.continued(record) is not None:
                return False  # It is history here, but the other side still has the class or file.
        named = found.declaration
        if any(declaration(owner) == named for owner in owners):
            return True
        currents = {self.current.get(owner) for owner in owners} - {None}
        if record is not None:
            return self.continued(record) in currents
        # A file that has moved keeps its page. A header with a name that nobody knows is damaged.
        known = found.former or self.definitions(named) or any(
            declaration(owner) == named for owner in self.manifest.page_source_mappings.values())
        return not known or any(current is not None and declaration(current) == named for current in currents)

    def pages(self, hashes: Mapping[str, str]) -> Iterator[_Found]:
        with StorageReadSession(self.wiki_dir).phase() as reader:
            for key, path in sorted(self.files.items()):
                data, owners = reader.read(path, MAX_EXPANDED_BYTES), self.claims.get(key, set())
                # The last sync has seen it like this, and has known what to do. But our manifest can have lost it since then.
                if sha256_bytes(data) == hashes.get(path) and (owners or path not in self.layout.origins):
                    continue
                try:
                    text = normalize_markdown(decode_markdown_bytes(data))
                except UnicodeDecodeError:
                    continue
                named = described_declaration(text, page_scope(path))
                if named is None:
                    continue
                found = _Found(path, named, text, data)
                if owners:
                    if not self._is_ours(found, owners):
                        yield found
                elif self.record(found) is not None or path not in hashes and self._is_from_hidden_merge(found):
                    # No sync has written a page that no commit has recorded. A person can have copied it.
                    yield found

    def _is_from_hidden_merge(self, found: _Found) -> bool:
        """Whether a page has probably come with a merge whose commits a shallow clone lacks.

        Only the page itself can tell then. So it has to be about a class or
        file that has no page yet.
        """
        return self.commits.has_hidden_merge and found.path in self.commits.pages("HEAD") and any(
            owner not in self.origins for owner in self.definitions(found.declaration))


class _Records:
    """The manifest with the pages of other branches."""

    def __init__(self, search: _Search):
        manifest = search.manifest
        self.search = search
        self.sources = dict(manifest.sources)
        self.mappings = dict(manifest.page_source_mappings)
        self.baselines = dict(manifest.evidence_baselines)
        self.tombstones = dict(manifest.tombstones)
        self.retired = dict(retired_entity_mappings(manifest))
        texts = retired_entity_semantics(manifest)
        self.texts = {path: dict(texts[owner]) for path, owner in self.retired.items() if owner in texts}
        self.files: dict[str, str] = {}
        self.origins: dict[ManifestPageSource, ManifestPageSource] = {}
        self.repeated: dict[str, ManifestPageSource] = {}
        self.combined: dict[str, str] = {}
        self.former: dict[str, str] = {}  # The names of history pages in their branch, with those in this manifest.
        self.names = set(search.claims) | set(search.files)

    def _name(self, found: _Found) -> str:
        """Return the name of a page in the manifest. Another page can have that of its file."""
        if portable_path_key(found.path) not in self.search.claims:
            return found.path
        kind = PageKind.ENTITIES if found.scope == "entity" else PageKind.MODULES
        name = next(name for number in count(2) if portable_path_key(
            name := canonical_path(kind, f"{Path(found.path).stem}_{number}")) not in self.names)
        self.names.add(portable_path_key(name))
        self.files[name] = found.path
        return name

    def add(self, found: _Found, record: _Record | None, current: ManifestPageSource | None) -> str:
        """Record a page as if this branch had written it, for its current declaration or as a former one. Return its name."""
        source, name = declaration(current) if current is not None else found.declaration
        path = self._name(found)
        # The evidence of a class or file that is gone comes from the branch that has seen it last, if it was at the same place there.
        evidence = record if record is not None and current is None and declaration(record.owner) == (source, name) else None
        if name is None and source not in self.search.manifest.sources and (current is not None or not found.former):
            # Without a current module, the sync finds that the file is gone.
            data = self.search.inventory.get(source, {})
            texts = (recorded_texts(record.manifest, record.owner) if record is not None else None) or current_texts(
                self.search.inventory, ManifestPageSource("module", source))
            seen = evidence.manifest.sources.get(source, {}) if evidence is not None else {}
            baseline = evidence.manifest.evidence_baselines.get(evidence.page) if evidence is not None and seen else None
            self.mappings[path] = ManifestPageSource("module", source)
            self.tombstones.pop(path, None)  # A person can have had a page with this name.
            self.baselines[path] = baseline or ManifestEvidenceBaseline.unknown(EVIDENCE_NOT_RECORDED)
            self.sources[source] = {
                "hash": seen.get("hash", _ANOTHER_CONTENT), "semantic_hash": seen.get("semantic_hash", _ANOTHER_CONTENT),
                "module_page": Path(path).stem,
                "language": data.get("language") or _infer_language_from_path(source),
                "entities": [], "entity_pages": {}, "entity_page_occurrences": [],
                "generated_semantics": {"module": deepcopy(dict(texts))} if texts else {},
            }
            return path
        self.tombstones[path] = evidence.tombstone if evidence is not None else _UNKNOWN
        if name is None:
            self.mappings[path] = ManifestPageSource("module", source)
            return path
        # A free number for all definitions of this name. The current ones keep theirs.
        numbers = [int(owner.occurrence or 0) for owner in self.mappings.values() if declaration(owner) == (source, name)]
        recorded = Counter(map(str, self.sources.get(source, {}).get("entities", ())))[name]
        owner = ManifestPageSource("entity", source, name, max([*numbers, recorded]) + 1)
        self.mappings[path] = owner
        if current is not None:
            self.origins[current] = owner
        if current is not None or not found.former or found.text.startswith(SOURCE_MEMBER_REMOVED_HEADER):
            self.retired[path] = owner
            texts = (recorded_texts(record.manifest, record.owner) if record is not None else None) or (
                current_texts(self.search.inventory, current) if current is not None else None)
            if texts is not None:
                self.texts[path] = {group: deepcopy(texts.get(group) or ("" if group == "description" else {}))
                                    for group in ("description", "attributes", "methods")}
        return path

    def finish(self, hashes: Mapping[str, str]) -> SyncManifest:
        texts, rows, refresh = self.search.other_texts(self.mappings, self.files, self.origins, hashes)
        # A sync has to write what belongs to a page that moves or goes, even if the source is the same.
        moved = (*self.repeated.values(), *self.origins, *(self.mappings[path] for path, file in self.files.items() if file != path))
        refresh |= {owner.source_path for owner in moved}
        manifest = self.search.manifest
        result = replace(
            manifest, sources=self.sources, page_source_mappings=self.mappings, evidence_baselines=self.baselines,
            tombstones=self.tombstones,
            merged=MergedPages(
                self.files, self.origins, self.repeated, self.combined, texts=texts, rows=rows, refresh=refresh,
                aside=frozenset(self.search.layout.aside), names={**self.search.layout.names, **self.former, **self.search.names()},
                of_persons=self.search.layout.keys_of_persons, given_way=frozenset(self.search.layout.given_way)),
            generation_inputs=with_entity_retirement_state(manifest.generation_inputs, self.retired, generated_semantics=self.texts),
        )
        result._validate_operational_state()
        return result


class _Decisions:
    """Give every page of another branch a place."""

    def __init__(self, records: _Records, pages: list[_Found], generate: Callable[[ManifestPageSource], str | None]):
        self.records, self.search, self.generate = records, records.search, generate
        # The recorded names of the pages of current declarations: our own ones, and those that a page gets here.
        self.places: dict[ManifestPageSource, str] = {}
        self.settled: dict[ManifestPageSource, str] = {}
        self.parts: dict[ManifestPageSource, list[_Part]] = {}
        self.dropped: dict[ManifestPageSource, list[Dropped]] = {}
        self.lost: dict[Declaration, list[str]] = defaultdict(list)
        manifest, brought = self.search.manifest, {portable_path_key(found.path) for found in pages}
        for path, owner in sorted(manifest.page_source_mappings.items()):
            if path not in manifest.tombstones:
                self.places[owner] = path
            if (key := portable_path_key(path)) not in self.search.files or key in brought:
                self.lost[declaration(owner)].append(path)

    def _own_page(self, current: ManifestPageSource) -> str | None:
        origin = self.search.origins.get(current)
        return self.places.get(origin) if origin is not None else None

    def _has_page(self, current: ManifestPageSource) -> bool:
        return current in self.settled or (path := self._own_page(current)) is not None and (
            path not in self.lost[declaration(self.search.origins[current])])

    def settle(self, found: _Found) -> None:
        record = self.search.record(found)
        if record is not None:
            current = self.search.continued(record)
        else:
            definitions = self.search.definitions(found.declaration)
            current = next((owner for owner in definitions if not self._has_page(owner)), next(iter(definitions), None))
        if current is None:
            self._settle_former(found, record)
            return
        if self._has_page(current):
            self._settle_second(found, record, current)
            return
        self.parts[current] = [self._part(found, record, current)]
        if (path := self._own_page(current)) is not None:
            self.records.files[path] = found.path
            self.lost[declaration(self.search.origins[current])].remove(path)
            self.settled[current] = path
        else:
            self.settled[current] = self.records.add(found, record, current)

    def _part(self, found: _Found, record: _Record | None, current: ManifestPageSource) -> _Part:
        search = self.search
        base = record.base if record is not None else None
        earlier = search.earlier(base, current, record.owner if record is not None else None, search.origins.get(current))
        data = search.commits.read_page(base, earlier[0]) if base is not None and earlier is not None else None
        return _Part(record.order if record is not None else 0, found.path, without_notice(found.text), page_text(data) if data is not None else None)

    def _own_record(self, path: str, owner: ManifestPageSource) -> _Record | None:
        """Return the record of a page that has been ours all the time."""
        commits, manifest = self.search.commits, self.search.manifest
        if path not in manifest.page_source_mappings or manifest.page_source_mappings[path] != owner:
            return None
        # If only one side has changed it, the wiki has this version.
        order = next((number for number, branch in enumerate(commits.branches) if (blob := commits.recorded_pages(branch.commit).get(path)) is not None
                      and commits.has_version(path, blob)), None)
        return _Record(manifest, path, commits.branches[order].base or commits.branches[1].base, order, True) if order is not None else None

    def _combined(self, parts: list[_Part], page: str, current: ManifestPageSource, known: Mapping) -> tuple[Combined | None, list[Dropped]]:
        """Add the texts of all branches in their order, on the given page. Return them with those that somebody has decided against."""
        layout, headings = self.search.layout, TABLES[current.scope]
        generated, chosen = self.generate(current), next((layout.chosen[part.file] for part in parts if part.file in layout.chosen), ())
        parts = sorted(parts, key=lambda part: part.order)
        text, losses = parts[0].text, Losses(0)
        for number, part in enumerate(parts[1:], 1):
            result = combine_described(
                Versions(text, part.text, part.before), page if number == len(parts) - 1 else text, generated, headings, known, chosen)
            if result is None or result.undecided:
                return result, []
            losses.follow(result, number)
            text = result.text
        dropped = []
        for number, names in losses.rows():
            place = self._place_of(parts[number])
            if place is None:
                return Combined(text, names), []  # Nobody could read it again.
            dropped.append(Dropped(parts[number].file, names, *place))
        return Combined(text), dropped

    def _place_of(self, part: _Part) -> tuple[str, str] | None:
        """Return a commit that has this version of a page, with its name there. Somebody can have edited the page since the merge."""
        commits, origin, file = self.search.commits, self.search.layout.origins.get(part.file), part.file
        places = [*([(origin.commit, origin.page)] if origin is not None else []), *([(commits.head, file)] if commits.head is not None else [])]
        if part.order < len(commits.branches):
            places.append((commits.branches[part.order].commit, file))
        return next((place for place in places if (blob := commits.recorded_pages(place[0]).get(place[1])) is not None and commits.has_version(file, blob)), None)

    def _settle_former(self, found: _Found, record: _Record | None) -> None:
        # Our record of it can have another name. Pages of what is gone have made room there.
        lost, manifest = self.lost[found.declaration], self.search.manifest
        own = sorted((path for path in lost if path in manifest.tombstones or self.search.current.get(manifest.page_source_mappings[path]) is None),
                     key=lambda path: (path in manifest.tombstones) != found.former)
        if own:
            path = own[0]
            self.records.files[path] = found.path
            lost.remove(path)
        else:
            path = self.records.add(found, record, None)
        if record is not None:
            self.records.former[record.page] = path

    def _settle_second(self, found: _Found, record: _Record | None, current: ManifestPageSource) -> None:
        """Decide between two pages for the same class or module."""
        search, records, headings = self.search, self.records, TABLES[found.scope]
        path = self.settled.get(current) or self._own_page(current)
        assert path is not None
        origin = search.origins.get(current)
        now = current_texts(search.inventory, current) or {}
        theirs = recorded_texts(record.manifest, record.owner) if record is not None else None
        ours = recorded_texts(search.manifest, origin) if origin is not None else None
        base = record.base if record is not None else None
        state = search.commits.manifest(base) if base is not None else None
        earlier = search.earlier(base, current, record.owner if record is not None else None, origin)
        before = recorded_texts(state, earlier[1]) if state is not None and earlier is not None else None
        # The state of the branch that has given a page up does not have its texts any more.
        former = search.earlier_texts(found.path) if found.former else ()
        known = known_texts(shown_semantics(texts) for texts in (
            now, theirs, ours, before, *search.texts_of_others(current), *search.texts_of_sides(found.path), *former) if texts is not None)
        fits, ours_fits = self._fit(current, now, {record.owner: theirs} if record is not None else {}, state), self._fit(
            current, now, {origin: ours} if origin is not None else {}, state)
        if earlier is None and record is not None and record.is_side and origin is not None:
            # If only one of two new classes has the name of the current one, the other one is something else.
            named, ours_named = (declaration(owner) == declaration(current) for owner in (record.owner, origin))
            if named != ours_named:
                fits, ours_fits = fits and named, ours_fits and ours_named
        file = records.files.get(path, path)
        old = search.page(file, records.mappings[path])
        if old is None:  # Nobody can read it, so it stays as it is.
            records.add(found, record, None)
            self._tell_kept(found, ())
            return
        written, ours_written = (has_own_text(page.text, headings, known) for page in (found, old))
        if fits and not ours_fits and current not in self.parts:
            self._take_over(path, found, record, current, old if ours_written else None)
            return
        if not written and not (fits and (ours_written or current in self.parts)):
            records.repeated[found.path] = current
            return
        parts = [*(self.parts.get(current) or [self._part(old, search.own_record(file) or self._own_record(path, records.mappings[path]), current)]),
                 self._part(found, record, current)]
        combined, dropped = self._combined(parts, old.text, current, known) if fits else (None, [])
        if combined is not None and not combined.undecided:
            self.parts[current], self.dropped[current] = parts, [replace(row, path=path) for row in dropped]
            records.repeated[found.path] = current
            records.combined.pop(path, None)
            if combined.text != old.text:
                records.combined[path] = combined.text
        elif fits and current not in self.parts and (combined is None and not ours_written or theirs == now != ours):
            self._take_over(path, found, record, current, old if ours_written else None)
        else:
            records.add(found, record, None)
            self._tell_kept(found, combined.undecided if combined is not None else ())

    @staticmethod
    def _fit(current: ManifestPageSource, now: Mapping, recorded: Mapping[ManifestPageSource, Mapping | None], before: SyncManifest | None) -> bool:
        """Whether a recorded class can be the current one, although only one of the two has the current text."""
        for owner, texts in recorded.items():
            if owner == current and before is not None and owner in before.page_source_mappings.values() and (
                    owner.scope == "module" or before.sources.get(owner.source_path, {}).get("entities", []).count(owner.entity_name) == 1):
                continue  # It has been there since before both branches.
            # If each branch has added a class with this name, they can be different ones. The source has only one of them now.
            if texts is not None and texts != now and are_unrelated(texts, now):
                return False
        return True

    def _take_over(self, path: str, found: _Found, record: _Record | None, current: ManifestPageSource, old: _Found | None) -> None:
        """Give the place of our page to another one. Ours stays as a former page if somebody has written on it."""
        self.parts[current], self.dropped[current] = [self._part(found, record, current)], []
        if old is not None and current.scope == "entity":
            # A class gets a record of its own, and so ours stays by itself.
            self.settled[current] = self.records.add(found, record, current)
        else:
            self.records.files[path] = found.path
            self.settled[current] = path
            if old is not None:
                self.records.add(old, _Record(self.search.manifest, path), None)
            else:
                self.records.repeated[self.search.files[portable_path_key(path)]] = current
        if old is not None:
            self._tell_kept(old, ())

    def _tell_kept(self, page: _Found, undecided: tuple[str, ...]) -> None:
        about = " in ".join(filter(None, reversed(page.declaration)))
        reason = f"both branches have changed the same text about {about} ({', '.join(undecided)})" if undecided else (
            f"both branches have a page about {about}, and the other one fits the source better")
        self.search.layout.kept.append((page.path, reason))


def _has_unknown_pages(wiki_dir: Path, files: Iterable[str], hashes: Mapping[str, str]) -> bool:
    """Whether a page has come or changed since the last sync that does not belong to a class or module."""
    with StorageReadSession(wiki_dir).phase() as reader:
        return any(sha256_bytes(reader.read(path, MAX_EXPANDED_BYTES)) != hashes.get(path) for path in files)


def with_unrecorded_pages(
    wiki_dir: Path, manifest: SyncManifest, inventory: Mapping[str, Mapping], *, commits: WikiCommits, layout: Layout,
    trace: Callable[[SyncManifest], Origins], generate: Callable[[ManifestPageSource], str | None], artifacts=None,
    leaving: Set[str] = frozenset(),
) -> SyncManifest:
    """Return the manifest with the pages that merged branches have brought.

    ``layout`` tells which page of which commit a file has after a merge. It
    gets the texts that somebody has decided against, and the pages that have
    to stay next to another one. ``trace`` follows the recorded declarations of
    a manifest into the current source, and ``generate`` returns the page of a
    current one. ``artifacts`` are those of the last sync. ``leaving`` are the
    keys of pages that go anyway.
    """
    # The page of another branch can have the name of one that leaves.
    ignored = leaving - {portable_path_key(path) for path in layout.origins} | layout.keys_of_persons | {portable_path_key(path) for path in layout.given_way}
    files = {key: path for key, (path, regular) in _inspected_pages(wiki_dir).items() if regular and key not in ignored}
    hashes, claims = _recorded_hashes(artifacts), _prior_ownership(manifest).claims
    if not commits.other_states() and not _has_unknown_pages(wiki_dir, (path for key, path in files.items() if key not in claims), hashes):
        return manifest
    search = _Search(wiki_dir, manifest, inventory, commits, layout, trace, files)
    # A former page only gets a place that no other one needs.
    pages = sorted(search.pages(hashes), key=lambda found: (found.former, *map(str, found.declaration), search.order(found), _in_order(found.path)))
    if not pages:
        texts, rows, refresh = search.other_texts(manifest.page_source_mappings, {}, {}, hashes)
        return replace(manifest, merged=MergedPages(texts=texts, rows=rows, refresh=refresh, names={**layout.names, **search.names()},
                                                    of_persons=layout.keys_of_persons, given_way=frozenset(layout.given_way)))
    decisions = _Decisions(_Records(search), pages, generate)
    for found in pages:
        decisions.settle(found)
    layout.dropped += (row for rows in decisions.dropped.values() for row in rows)
    return decisions.records.finish(hashes)


__all__ = ["with_unrecorded_pages"]

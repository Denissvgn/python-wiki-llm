"""Verify generated Markdown inside a pair of immutable drift snapshots.

The committed base supplies rendering policy. Neither its Markdown nor the
candidate's manifest is an oracle for the expected content of a live page.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass, replace
import json
from pathlib import Path

from llm_wiki_engine.canonical_json import compact_text
from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_evidence import hash_json
from llm_wiki_engine.knowledge_storage import MAX_OBJECT_BYTES, KnowledgeStorageError
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.markdown_sections import WrittenTexts
from llm_wiki_engine.source_retirement import SOURCE_MEMBER_REMOVED_HEADER, historical_entity_semantics
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.sync_manifest import (
    MANIFEST_FILENAME, ManifestPageSource, PRODUCER_BASIS_INCOMPATIBLE, SyncManifest, TOMBSTONE_SOURCE_MISSING,
)
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, collect_wiki_pages, mcp_uri

from . import bootstrap_runtime as generator
from .change_selection import _safe_diff_path
from .described_pages import recorded_rows, recorded_texts, repeated_rows
from .drift_admission import named_paths
from .drift_comparison import Docstrings, SectionDifference, compare_page, described_row, described_rows
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_lookups import LookupLimits
from .drift_mapping import EndpointMapping, SectionImpact, map_affected_sections
from .drift_owners import OwnedPage, _generator_inventory
from .drift_projection import SyncBasis, accepted_source_depth, project_sources, sync_basis
from .drift_python import PythonExport
from .drift_reachability import GraphLimits
from .drift_sections import _wiki_root
from .drift_snapshots import DriftEndpoint, DriftSnapshots, DriftSource
from .drift_traversal import FlowVerification
from .drift_view_projection import ViewProjection, project_views
from .drift_views import ViewPage
from .knowledge_orchestration import runtime_generation_options

_SOURCE_KINDS = {PageKind.MODULES, PageKind.ENTITIES}
_ENTRY_KINDS = {PageKind.FLOWS, PageKind.WORKFLOWS}
_OTHER_KINDS = {PageKind.GUIDES, PageKind.INFRASTRUCTURE}
_ERRORS = (ValueError, KeyError, TypeError, OSError, RecursionError, OverflowError)
_UNRECORDED = "Current page without a recorded owner"


@dataclass(frozen=True)
class ContentMismatch:
    """An owned obligation. Human prose is absent from both comparison hashes."""

    path: str
    kind: PageKind
    source: str | None
    symbol: str | None
    occurrence: int | None
    category: str | None
    difference: SectionDifference


@dataclass(frozen=True)
class ContentVerification:
    """Carry identical mismatches or proven subsets for the same owner.

    The verdict rests on `rules`: every page in scope was rendered from
    committed source and compared. `analysis` holds what committed ownership
    metadata and static analysis could not establish about that source. No
    generated page claims it, so a gap there cannot hide a mismatch or make
    the comparison incomplete.
    """

    mapping: SectionImpact
    introduced: tuple[ContentMismatch, ...]
    base_debt: tuple[ContentMismatch, ...]
    unclassified: tuple[ContentMismatch, ...]
    resolved: tuple[ContentMismatch, ...]
    rules: tuple[RuleFacts, ...]
    analysis: tuple[RuleFacts, ...]
    # Keep the independent traversal commitments available after both
    # temporary trees close, without retaining source or rendered bodies.
    base_flows: Mapping[str, FlowVerification]
    head_flows: Mapping[str, FlowVerification]
    # The same rules without the gaps that are older than the change, and
    # whether the change contains anything that a page can depend on.
    caused: tuple[RuleFacts, ...] = ()
    older: RuleFacts | None = None
    reaches_wiki: bool = True

    @property
    def complete(self) -> bool:
        return all(rule.complete for rule in self.rules)

    def attributed(self) -> ContentVerification:
        """Let the verdict on a proposed change rest on the gaps that it causes.

        Older gaps move to the analysis, where the report still lists them. A
        writer must not use this view, because its output includes their pages.
        """
        analysis = (*self.analysis, self.older) if self.older else self.analysis
        return replace(self, rules=self.caused, analysis=analysis, caused=(), older=None)

    def definitions(self) -> dict[str, dict]:
        """Plan a report. Accepted policy may also require analysis, never waive a rule."""
        return {
            facts.rule: facts.definition(required=required)
            for group, required in ((self.rules, True), (self.analysis, False)) for facts in group
        }


@dataclass(frozen=True)
class _Wiki:
    root: Path | None
    pages: Mapping[str, PageKind]
    manifest: SyncManifest | None
    gaps: tuple[str, ...]


def manifest_present(endpoint: DriftEndpoint, wiki: str) -> bool:
    """Distinguish a missing initial baseline from an unreadable existing one."""
    path = MANIFEST_FILENAME if wiki == "." else f"{wiki}/{MANIFEST_FILENAME}"
    return locate_exact_repository_path(endpoint.root, path) is not None


def language_coverage(endpoint: DriftEndpoint) -> RuleFacts:
    """Keep files in unsupported languages visible. No generated page claims their contents."""
    rule = "source-languages"
    request, row = endpoint.accepted.admission.language_evidence(rule, scope="head")
    return RuleFacts(rule, "1", (request,), (row,))


def file_coverage(endpoint: DriftEndpoint) -> RuleFacts:
    """Keep files and submodules visible that a sync of the same commit leaves out."""
    rule = "source-files"
    files, row = endpoint.accepted.admission.file_evidence(rule, scope="head")
    submodules = Collector("submodules", "head")
    names = endpoint.submodules
    return RuleFacts(rule, "1", (files, submodules), (row, submodules.row(
        rule, observed=len(names), emitted=0,
        reason=f"Submodules are not read: {named_paths(names)}" if names else None,
        recovery="Review the content of these submodules in their own repositories" if names else None,
    )))


def _committed_wiki(
    endpoint: DriftEndpoint, wiki_dir: str,
) -> _Wiki:
    try:
        root = _wiki_root(endpoint, wiki_dir)
        pages = {}
        destinations = set()
        for page in collect_wiki_pages(root):
            key = portable_path_key(page.relative_path)
            if key in destinations:
                return _Wiki(None, {}, None, ("Ambiguous committed wiki destination",))
            destinations.add(key)
            pages[page.relative_path] = page.kind
    except _ERRORS:
        return _Wiki(None, {}, None, ("Missing or unsafe committed wiki",))

    return _Wiki(root, pages, None, ())


def _with_ownership(wiki: _Wiki, mapping: EndpointMapping) -> _Wiki:
    # Render and classify with the same committed metadata used for the
    # source-to-section join, including the same failure and work budget.
    if wiki.root is not None and mapping.manifest is None:
        return replace(wiki, gaps=("Committed wiki ownership unavailable",))
    return replace(wiki, manifest=mapping.manifest)


def _enabled_views(prior: _Wiki) -> tuple[frozenset[PageKind], bool, str]:
    manifest = prior.manifest
    present = set(prior.pages.values())
    if manifest is None:
        return frozenset(present | {PageKind.INDEX}), True, "auto"
    options = runtime_generation_options(
        surfaces=manifest.surfaces, generation_inputs=manifest.generation_inputs,
        include_tests=(), preserve_semantic=True,
    )
    enabled = {PageKind.INDEX} | (present & _OTHER_KINDS)
    for surface, kinds in (
        ("workflows", {PageKind.WORKFLOWS}), ("flows", {PageKind.FLOWS}),
        ("dependencies", {PageKind.DEPENDENCIES, PageKind.LOAD_ORDER}),
        ("api_contracts", {PageKind.API_CONTRACTS}),
    ):
        if options[surface + "_enabled"] or (surface not in manifest.surfaces and present & kinds):
            enabled.update(kinds)
    return frozenset(enabled), bool(options["data_flow_enabled"]), str(options["dependency_graph_detail"])


@dataclass(frozen=True)
class _Expected:
    pages: Mapping[str, str]
    owners: Mapping[str, OwnedPage | ViewPage]
    views: ViewProjection
    rules: tuple[RuleFacts, ...]
    docstrings: Mapping[str, str]


def _expected_content(
    endpoint: DriftEndpoint, mapping: EndpointMapping, scope: str, retained: frozenset[str],
    *, prior: DriftEndpoint, wiki_dir: str, wiki: _Wiki, limits: LookupLimits,
) -> _Expected:
    enabled, data_flow, detail = _enabled_views(wiki)
    depth = accepted_source_depth(wiki.manifest)
    modules = project_sources(
        endpoint, mapping, retained_paths=retained, scope=scope,
        dependencies_enabled=PageKind.DEPENDENCIES in enabled, depth=depth,
    )
    if depth != "full" and not modules.evidence.complete:
        # An uncertain shallow roster cannot justify a full-depth index
        # comparison or prove that a former view was retired.
        enabled = frozenset()
    views = project_views(
        endpoint, mapping, retained_paths=retained, scope=scope, enabled=enabled,
        prior=prior if wiki.root else None, accepted_manifest=wiki.manifest, wiki_dir=wiki_dir,
        data_flow=data_flow, dependency_graph_detail=detail, limits=limits,
    )
    owners: dict[str, OwnedPage | ViewPage] = {
        t.path: t.expected for t in mapping.targets if t.expected is not None
    }
    owners.update((p.path, p) for p in mapping.views.pages if p.path in views.pages)
    owners.update((p.path, p) for p in views.infrastructure)
    return _Expected({**modules.pages, **views.pages}, owners, views, (modules.evidence, views.evidence),
                     modules.docstrings)


def _former_owner(path: str, wiki: _Wiki) -> ManifestPageSource | None:
    """Return the declaration that is gone, if the last sync has kept this page for it.

    Only the record of the same wiki can tell. A sync gives such a page another
    name or number if a current declaration needs its own, and one change can
    contain several syncs. The base then need not know the page.
    """
    if wiki.manifest is None:
        return None
    owner, tombstone = wiki.manifest.page_source_mappings.get(path), wiki.manifest.tombstones.get(path)
    if owner is None or tombstone is None:
        return None
    # Another version of the generator does not take over the earlier evidence.
    known = tombstone.reason == TOMBSTONE_SOURCE_MISSING or tombstone.unknown_reason == PRODUCER_BASIS_INCOMPATIBLE
    return owner if known else None


def _retired_content(path: str, text: str, wiki: _Wiki, current: Set[ManifestPageSource]) -> bool:
    """A marker alone cannot retire a live page or prove the old identity.

    Sync marks a page for a missing file or for one removed declaration. Its
    record has to name this declaration. No ``current`` one has the same place
    in its source, except for a file whose path another one has taken.
    """
    owner = _former_owner(path, wiki)
    return (text.startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER)) and owner is not None
            and (owner.scope == "module" or owner not in current))


def _recorded_page(path: str, recorded: ManifestPageSource) -> OwnedPage:
    kind = PageKind.MODULES if recorded.scope == "module" else PageKind.ENTITIES
    return OwnedPage(recorded.source_path, path, kind, mcp_uri(kind, Path(path).stem), (),
                     recorded.entity_name, recorded.occurrence)


def _recorded_texts(
    manifests: Iterable[SyncManifest | None], owner: OwnedPage | ViewPage,
) -> tuple[set[tuple[str, str]], tuple[str, ...], Mapping | None]:
    """Return what earlier syncs wrote on one source page: its table rows and docstrings.

    The record can only show that nobody wrote a text by hand. A stale row
    remains a difference in either case. The last value is the record that the
    next sync of the page uses.
    """
    rows: set[tuple[str, str]] = set()
    docstrings: list[str] = []
    latest: Mapping | None = None
    if not isinstance(owner, OwnedPage):
        return rows, (), None
    for manifest in manifests:
        semantics = manifest.sources.get(owner.source, {}).get("generated_semantics") if manifest else None
        if not manifest or not isinstance(semantics, Mapping):
            continue
        repeated = semantics.get("entity_occurrences", {}).get(owner.symbol, ())
        records = [semantics.get("module")] if owner.kind is PageKind.MODULES else [
            # A sync of this page uses the record of its own definition.
            *repeated[(owner.occurrence or 1) - 1:owner.occurrence], semantics.get("entities", {}).get(owner.symbol),
            *repeated,
        ]
        if owner.kind is PageKind.ENTITIES and owner.path in manifest.tombstones:
            # A class that went away can come back. Its record has moved since.
            records.append(historical_entity_semantics(
                manifest, ManifestPageSource("entity", owner.source, owner.symbol, owner.occurrence),
            ))
        rows.update(described_row(name, form) for _, name, texts in repeated_rows(semantics, owner.symbol, owner.occurrence)
                    for forms in texts for form in forms)
        for record in records:
            shown = generator.shown_semantics(record) if isinstance(record, Mapping) else None
            latest = latest or shown
            for group in (shown or {}).values():
                if isinstance(group, Mapping):
                    rows.update(described_row(name, text) for name, texts in group.items() for text in texts)
                else:
                    docstrings.extend(text for text in group if text)
    return rows, tuple(docstrings), latest


def _written_texts(manifests: Iterable[SyncManifest | None], owner: OwnedPage | ViewPage) -> WrittenTexts | None:
    """Return what the last sync has written into each row of a source page, for its next one."""
    if not isinstance(owner, OwnedPage):
        return None
    source = ManifestPageSource("module" if owner.kind is PageKind.MODULES else "entity", owner.source, owner.symbol, owner.occurrence)
    return next((recorded_rows(manifest, source) for manifest in manifests
                 if manifest is not None and recorded_texts(manifest, source) is not None), None)


def _difference(
    owner: OwnedPage | ViewPage, difference: SectionDifference,
) -> ContentMismatch:
    return ContentMismatch(
        owner.path, owner.kind, owner.source, owner.symbol,
        owner.occurrence if isinstance(owner, OwnedPage) else None,
        owner.category if isinstance(owner, ViewPage) else None, difference,
    )


def _row_mismatches(item: ContentMismatch) -> tuple[ContentMismatch, ...]:
    """Keep row identities qualified by the same page, owner and locator."""
    section = item.difference
    return tuple(
        replace(item, difference=SectionDifference(
            section.locator, section.heading_path, "obsolete-row", None, digest,
        ))
        for digest in section.obsolete_rows
    )


def _partial_repair(item: ContentMismatch, prior: ContentMismatch | None) -> bool:
    """The owner and expected content must be unchanged for a live section."""
    if prior is None or replace(item, difference=prior.difference) != prior:
        return False
    before, after = prior.difference, item.difference
    if before.reason == "missing-page":
        return after.reason == "missing-section" or (
            after.row_delta is not None and bool(after.row_delta.missing) and not after.row_delta.extra
        )
    return (
        before.expected_hash == after.expected_hash
        and before.row_delta is not None and after.row_delta is not None
        and after.row_delta.reduces(before.row_delta)
    )


@dataclass(frozen=True)
class _Inspection:
    # A missing key means no verified read. Each checked page records the
    # headings excluded from that endpoint's structural comparison.
    excluded: Mapping[str, frozenset[str]]
    mismatches: tuple[ContentMismatch, ...]
    evidence: RuleFacts
    observed: Mapping[str, str]
    index_omissions: Mapping[str, frozenset[str]]
    # Reasons that concern a single page, and a digest of every text read.
    limited: Mapping[str, frozenset[str]]
    texts: Mapping[str, str | None]

    def without(self, pages: Set[str]) -> RuleFacts:
        """Restate the evidence for all pages except these."""
        request, = self.evidence.collectors
        row, = self.evidence.coverage
        gaps = set(self.evidence.limitations)
        for page in pages:
            gaps.difference_update(f"{page}: {reason}" for reason in self.limited[page])
        missing = sum(page not in self.excluded for page in pages)
        return RuleFacts(self.evidence.rule, self.evidence.version, (request,), (request.row(
            self.evidence.rule, observed=row["observed"] - missing, emitted=row["emitted"],
            reason="; ".join(sorted(gaps)) or None, recovery=row["recovery"] if gaps else None,
        ),), limitations=tuple(gaps))

    def covers(self, item: ContentMismatch) -> bool:
        omitted = self.excluded.get(item.path)
        if omitted is None:
            return False
        headings = item.difference.heading_path
        if headings:
            heading = headings[-1].casefold()
            if item.kind is PageKind.INDEX and heading in self.index_omissions:
                key = item.difference.row_key
                return key is not None and key not in self.index_omissions[heading]
            return heading not in omitted
        # A header is independent of the roster. A whole-page commitment
        # or ordering comparison requires the complete set of sections.
        return not omitted or item.difference.reason == "stale-header"


def _inspect_content(
    scope: str, wiki: _Wiki, expected: _Expected, *, limits: LookupLimits,
    prior: _Wiki, retired: Mapping[str, OwnedPage | ViewPage], unowned: Set[str],
    basis: SyncBasis, unbound: Set[str] = frozenset(),
    previous: _Expected | None = None,
    previous_actual: Mapping[str, str] | None = None,
    split: frozenset[str] = frozenset(),
) -> _Inspection:
    """Bound the read and its mandatory recheck together, separately per endpoint."""
    rule = "generated-" + scope
    # Reserve the front of a bounded inspection for direct source destinations
    # and retirements. A truncated global view must not hide an API mismatch.
    direct = {p for p, owner in expected.owners.items() if isinstance(owner, OwnedPage)}
    paths = sorted(
        expected.pages.keys() | retired.keys(),
        key=lambda path: (path not in direct and path not in retired, path),
    )
    request = Collector("generated-pages", scope, limits.pages, limits.pages)
    gaps: set[str] = set(wiki.gaps)
    differences: list[ContentMismatch] = []
    checked: dict[str, frozenset[str]] = {}
    observed: dict[str, str] = {}
    limited: dict[str, set[str]] = defaultdict(set)
    texts: dict[str, str | None] = {}
    living = {
        ManifestPageSource("module" if owner.kind is PageKind.MODULES else "entity", owner.source, owner.symbol, owner.occurrence)
        for owner in expected.owners.values() if isinstance(owner, OwnedPage)
    } if retired else set()
    if unowned:
        gaps.add("Changed generated destinations without a verified owner: " + ", ".join(sorted(unowned)))
    if len(paths) > limits.pages:
        gaps.add("Generated page inspection budget exhausted")
    if wiki.root is not None:
        session = StorageReadSession(wiki.root, max_bytes=limits.bytes)

        def read(name: str) -> str | None:
            if name not in wiki.pages:
                return None
            remaining = min(limits.bytes // 2, limits.expanded_bytes) - session.bytes_read
            if remaining <= 0:
                raise ValueError("Generated content byte budget exhausted")
            try:
                return decode_markdown_bytes(session.read(name, min(remaining, MAX_OBJECT_BYTES)))
            except (KnowledgeStorageError, ValueError):
                raise ValueError(f"Unsafe, unreadable or over-budget Markdown at {name}") from None

        try:
            with session.phase():
                for path in paths[:limits.pages]:
                    owner = retired.get(path) or expected.owners.get(path)
                    if owner is None:
                        gaps.add(f"Missing generated owner for {path}")
                        continue
                    # A sync can carry the text of another page to this one.
                    origin = basis.origins.get(path)
                    former = origin.source_path if origin else None
                    try:
                        text = read(path)
                        moved = read(former) if former and former != path else None
                    except ValueError as exc:
                        gaps.add(str(exc))
                        continue
                    texts[path] = hash_json([text, moved]) if text is not None or moved is not None else None
                    if path in retired:
                        if text is not None and not _retired_content(path, text, wiki, living):
                            # Use the same structural commitment as for a missing
                            # page. The surviving prose is not part of the proof.
                            current = compare_page(kind=owner.kind, locator=owner.locator,
                                                   expected=text, actual=None)
                            limited[path].update(current.limitations)
                            digest = current.differences[0].expected_hash
                            differences.append(_difference(owner, SectionDifference(
                                owner.locator, (), "obsolete-page", None, digest,
                            )))
                        checked[path] = frozenset()
                        continue
                    omitted = (frozenset(h.casefold() for h in expected.views.excluded_headings)
                               if owner.kind is PageKind.INDEX else frozenset())
                    partial = expected.views.index_omissions if owner.kind is PageKind.INDEX else {}
                    excluded = omitted.difference(partial)
                    if excluded:
                        gaps.add(f"Unverified index sections: {', '.join(sorted(excluded))}")
                    for name, keys in partial.items():
                        gaps.add(f"Unverified index rows in {name}: {', '.join(sorted(keys))}")
                    # A sync of this side uses its own record.
                    manifests = (wiki.manifest, prior.manifest)
                    recorded, written, semantics = _recorded_texts(manifests, owner)
                    if origin and origin.previous_owner and former:
                        rows, texts_there, record = _recorded_texts(
                            manifests, _recorded_page(former, origin.previous_owner),
                        )
                        recorded |= rows
                        written = (*texts_there, *written)
                        semantics = record or semantics
                        if previous is not None and former in previous.pages:
                            recorded |= described_rows(
                                owner.kind, previous.pages[former], previous.docstrings.get(former),
                            )
                    result = compare_page(
                        kind=owner.kind, locator=owner.locator,
                        expected=expected.pages[path], actual=text,
                        previous=previous.pages.get(path) if previous is not None else None,
                        previous_actual=previous_actual.get(path) if previous_actual is not None else None,
                        excluded_headings=excluded,
                        index_rows={title: partial.get(title, frozenset())
                                    for title in split} if owner.kind is PageKind.INDEX else None,
                        recorded=recorded, rewritten=owner.source in basis.rewritten,
                        carried="" if path in basis.fresh else moved,
                        docstrings=Docstrings(
                            expected.docstrings.get(path),
                            previous.docstrings.get(path) if previous is not None else None, written, semantics,
                            _written_texts(manifests, owner),
                        ),
                    )
                    differences.extend(_difference(owner, delta) for delta in result.differences)
                    if path in unbound and not result.differences:
                        # A mismatch explains a missing owner. A page that is
                        # already current shows that its metadata was not saved.
                        limited[path].add(_UNRECORDED)
                    if result.limitations:
                        limited[path].update(result.limitations)
                    else:
                        checked[path] = omitted
                        # Reuse the same bounded, verified base read to distinguish
                        # a pre-existing example from newly disguised stale rows.
                        if scope == "base" and text is not None:
                            observed[path] = text
            session.recheck()
        except _ERRORS:
            # Nothing from an unverified read phase can establish a verdict.
            for results in (checked, differences, observed, limited, texts):
                results.clear()
            gaps.add("Generated page inspection or recheck failed")
    gaps.update(f"{path}: {reason}" for path, reasons in limited.items() for reason in reasons)
    row = request.row(
        rule, observed=len(paths), emitted=len(checked), reason="; ".join(sorted(gaps)) or None,
        recovery="Restore unambiguous committed page ownership and repeat verification" if gaps else None,
    )
    return _Inspection(checked, tuple(differences), RuleFacts(
        rule, "1", (request,), (row,), limitations=tuple(gaps),
    ), observed, expected.views.index_omissions,
        {path: frozenset(reasons) for path, reasons in limited.items() if reasons}, texts)


def _reaches_wiki(snapshots: DriftSnapshots, wiki_dir: str) -> bool:
    """Whether any page can depend on something that this change contains.

    The captured hashes cover sources, package files, infrastructure and
    selection controls. A page can also list a file by its path alone. The
    inventory shows whatever else an extractor reads, such as a TypeScript
    configuration above the source root.
    """
    base, head = snapshots.base, snapshots.head
    prefix = "" if wiki_dir == "." else portable_path_key(wiki_dir) + "/"

    def inputs(source: DriftSource) -> tuple:
        return source.snapshot.captured_content_hashes, source.admission.paths, source.inventory.inventory

    return bool(
        (base.source_present, base.links, base.submodules) != (head.source_present, head.links, head.submodules)
        or snapshots.changed_paths.intersection((*base.specs, *head.specs))
        or any(portable_path_key(path).startswith(prefix) for path in snapshots.changed_paths)
        or inputs(base.accepted) != inputs(head.accepted) or inputs(base.proposed) != inputs(head.proposed)
    )


def _endpoint_of(source: str) -> tuple[str | None, str]:
    """Split a collector's source into its endpoint and the subject at that endpoint."""
    if source in ("base", "head"):
        return source, ""
    if source.startswith("["):
        scope, *subject = json.loads(source)
        return (scope, compact_text(subject)) if scope in ("base", "head") else (None, source)
    scope, _, name = source.partition("/")
    return (scope, name) if scope in ("base", "head") and source != "base/head" else (None, source)


def _attribute_gaps(
    snapshots: DriftSnapshots, wiki_dir: str, reaches: bool, rules: tuple[RuleFacts, ...],
    after: _Expected, candidate: _Inspection, settled: Set[str], unchanged: Set[str], edited: Set[str],
) -> tuple[tuple[RuleFacts, ...], RuleFacts | None]:
    """Separate the gaps that this change causes from older ones.

    A gap is older if the change reaches nothing that a page depends on, or if
    it lies in the base alone. Otherwise both sides must have it, for a page or
    an index that the change leaves as it is. Any doubt keeps the gap.
    """
    prefix = "" if wiki_dir == "." else portable_path_key(wiki_dir) + "/"
    same_wiki = not any(portable_path_key(path).startswith(prefix) for path in snapshots.changed_paths)
    # A source without a usable page name has no owner to compare. Its own
    # content still shows whether the change touched it.
    affected = edited | {owner.source for path, owner in after.owners.items() if owner.source and path not in unchanged}

    def stage(facts: RuleFacts, row: dict) -> tuple[str, str, str]:
        return facts.rule.removesuffix("-base").removesuffix("-head"), row["origin"], _endpoint_of(row["source"])[1]

    earlier = {
        stage(facts, row): (row["status"], row["reason"]) for facts in rules for row in facts.coverage
        if _endpoint_of(row["source"])[0] == "base"
    }

    def older(facts: RuleFacts, row: dict) -> bool:
        scope, subject = _endpoint_of(row["source"])
        if not reaches or scope == "base":
            return True
        if scope is None or earlier.get(stage(facts, row)) != (row["status"], row["reason"]):
            return False
        if row["origin"] in ("lookup", "section-join"):
            return same_wiki
        if row["origin"] == "page-owners":
            source, = json.loads(subject)
            return source not in affected
        return False

    caused: list[RuleFacts] = []
    collectors: list[Collector] = []
    rows: list[dict] = []
    name = "older-gaps"
    for facts in rules:
        if facts is candidate.evidence and settled:
            collectors.append(Collector(f"{facts.rule}/pages", "head"))
            rows.append(collectors[-1].row(
                name, observed=len(settled), emitted=0,
                reason="; ".join(sorted(f"{page}: {reason}" for page in settled for reason in candidate.limited[page])),
                recovery="Review these pages separately. This change does not affect them",
            ))
            facts = candidate.without(settled)
        kept = []
        for collector, row in zip(facts.collectors, facts.coverage, strict=True):
            if row["status"] in ("complete", "inapplicable") or not older(facts, row):
                kept.append((collector, row))
                continue
            collectors.append(replace(collector, origin=f"{facts.rule}/{collector.origin}"))
            rows.append(dict(row, rule=name, origin=collectors[-1].origin))
        if len(kept) == len(facts.collectors):
            caused.append(facts)
            continue
        if not kept:
            # A finding can still name this rule, so the report has to define it.
            request = Collector("older-gaps", "base/head")
            kept.append((request, request.row(facts.rule, observed=0, emitted=0)))
        caused.append(replace(facts, collectors=tuple(c for c, _ in kept), coverage=tuple(r for _, r in kept),
                              limitations=()))
    return tuple(caused), RuleFacts(name, "1", tuple(collectors), tuple(rows)) if rows else None


def verify_generated_content(
    snapshots: DriftSnapshots, *, wiki_dir: str = DEFAULT_LAYOUT.wiki_dir,
    public_api: Iterable[PythonExport] = (), boundaries: Mapping[str, str] | None = None,
    manifests: Iterable[str] = (), lockfiles: Iterable[str] = (),
    page_size: int = 100, lookup_limits: LookupLimits = LookupLimits(),
    graph_limits: GraphLimits = GraphLimits(),
    full_scope: bool = False,
) -> ContentVerification:
    """Compare actual bytes on both sides, using the accepted base rendering policy.

    Full scope includes untouched generated pages, even those with no known
    source owner. Use the result after the snapshot context exits. Incomplete
    evidence cannot establish freshness, even when there are no mismatches.
    """
    if wiki_dir != ".":
        wiki_dir = _safe_diff_path(wiki_dir)
    prior = _committed_wiki(snapshots.base, wiki_dir)
    wiki = _committed_wiki(snapshots.head, wiki_dir)
    prefix = "" if wiki_dir == "." else wiki_dir + "/"
    # Guide titles and log presence affect the index. Log prose does not.
    # Keep infrastructure destinations themselves in the obligation set,
    # even when only their index roster can currently be reconstructed.
    changed = frozenset(
        canonical_path(PageKind.INDEX) if kind is PageKind.GUIDES else path
        for path, kind in {**prior.pages, **wiki.pages}.items()
        if kind is not PageKind.LOG and (
            prefix + path in snapshots.changed_paths or (full_scope and path in wiki.pages)
        )
    )
    log = canonical_path(PageKind.LOG)
    if (log in prior.pages) != (log in wiki.pages):
        changed |= {canonical_path(PageKind.INDEX)}
    mapping = map_affected_sections(
        snapshots, wiki_dir=wiki_dir, public_api=public_api, boundaries=boundaries,
        manifests=manifests, lockfiles=lockfiles, page_size=page_size, lookup_limits=lookup_limits,
        graph_limits=graph_limits, changed_pages=changed, full_scope=full_scope,
        verify_unbound_inventory=True,
    )
    prior = _with_ownership(prior, mapping.base)
    wiki = _with_ownership(wiki, mapping.head)
    # A head manifest can describe the current surfaces, even if the earlier
    # manifest is missing or malformed. It cannot establish historical debt.
    current_only = prior.manifest is None
    bound_pair = not current_only and wiki.manifest is not None
    retained = frozenset(prior.manifest.sources) if prior.manifest else frozenset()
    before = _expected_content(
        snapshots.base, mapping.base, "base", retained, prior=snapshots.base,
        wiki_dir=wiki_dir, wiki=prior, limits=lookup_limits,
    )
    basis = wiki if current_only else prior
    previous_endpoint = snapshots.head if current_only else snapshots.base
    survivors = (frozenset(wiki.manifest.sources) if wiki.manifest
                 else retained.union(_generator_inventory(previous_endpoint.accepted, retained)))
    after = _expected_content(
        snapshots.head, mapping.head, "head", survivors, prior=previous_endpoint,
        wiki_dir=wiki_dir, wiki=basis, limits=lookup_limits,
    )
    retired: dict[str, OwnedPage | ViewPage] = {}
    prior_owners = {} if current_only else before.owners
    records = prior.manifest.page_source_mappings if prior.manifest else {}
    latest = wiki.manifest.page_source_mappings if wiki.manifest else {}

    def recorded(path: str) -> OwnedPage | None:
        # The change can contain several syncs, and each of them can give a name
        # to another page. The last one knows whom the page describes.
        owner = latest.get(path) or records.get(path)
        return _recorded_page(path, owner) if owner is not None else None

    for path, owner in prior_owners.items():
        if isinstance(owner, OwnedPage):
            if path not in after.owners and after.rules[0].complete and snapshots.head.accepted.admission.complete:
                # The target can have moved the source without a refresh. A sync
                # retires the page under the owner that the record names.
                retired[path] = recorded(path) or owner
        elif owner.kind in _ENTRY_KINDS and after.views.proves_absent(owner.kind, path):
            retired[path] = owner
    # The target can lose a source without a refresh, and then neither side names
    # an owner for its page. The base names none at all if it contains a source
    # that nobody can read. The accepted record still knows these pages.
    head_basis = sync_basis(snapshots.head.accepted, wiki.manifest, wiki.root, survivors)
    if prior.manifest and after.rules[0].complete:
        orphans: set[str] = set()
        if not before.rules[0].complete and head_basis.pages is not None:
            orphans.update(records.keys() - head_basis.pages)
        if not before.rules[1].complete and after.rules[1].complete:
            orphans.update(mapping.base.managed or ())
        for path in (changed | orphans) - after.owners.keys() - retired.keys():
            kind = prior.pages.get(path)
            if (known := recorded(path)) is not None:
                retired[path] = known
            elif kind and kind in _ENTRY_KINDS and after.views.proves_absent(kind, path):
                retired[path] = ViewPage(path, kind, mcp_uri(kind, Path(path).stem), ())
    # A page that was obsolete before this change is debt, which the index shows.
    earlier = {page.path for page in before.views.departed}
    retired.update((page.path, page) for page in after.views.departed
                   if page.path not in after.owners and (page.path not in earlier or page.path in changed))

    # Split the same obligations on both sides, even if only one endpoint
    # has a partial roster. Unknown rows cannot establish debt or a repair.
    split = frozenset(before.views.index_omissions).union(after.views.index_omissions)
    baseline = _inspect_content("base", prior, before, limits=lookup_limits, split=split,
                                prior=prior, retired={}, unowned=set(),
                                basis=sync_basis(snapshots.base.accepted, prior.manifest, prior.root, retained))
    # The source-based roster already uses the new allocation at both
    # endpoints. Historical proof accounts only for deleted legacy paths.
    # A live successor still needs an independent structural comparison.
    migrated = {
        old for old, new in mapping.history.moves.items()
        if old in prior.pages and old not in wiki.pages and old not in after.owners
        and new in after.owners and new in wiki.pages and new in after.pages
        and prior.pages[old] == wiki.pages[new] == after.owners[new].kind
        and after.owners[new].kind in _ENTRY_KINDS
    }
    unbound = {path for path, bound in mapping.head.bindings.items() if not bound}
    old, new = (side.accepted.snapshot.captured_content_hashes for side in (snapshots.base, snapshots.head))
    edited = {path for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
    candidate = _inspect_content(
        "head", wiki, after, limits=lookup_limits, prior=prior, retired=retired, split=split,
        previous=None if current_only else before, previous_actual=None if current_only else baseline.observed,
        unowned=(changed - after.owners.keys() - retired.keys() - migrated
                 - before.views.standing - after.views.standing),
        unbound=unbound if mapping.head.lookup.evidence.complete else frozenset(),
        basis=head_basis,
    )
    debt = set(baseline.mismatches)
    def obligation(row: ContentMismatch) -> tuple[str, str, str | None]:
        return row.path, row.difference.locator, row.difference.row_key

    by_section = {obligation(row): row for row in baseline.mismatches}
    absent = {
        row.path: row for row in baseline.mismatches
        if row.difference.reason == "missing-page" and before.pages.get(row.path) == after.pages.get(row.path)
    }
    # A baseline section can span several obsolete rows. A partial fix may
    # leave a smaller section, or just a single row under another heading.
    for existing in baseline.mismatches:
        debt.update(_row_mismatches(existing))
    # The change neither edited these pages nor what they should contain.
    unchanged = {
        path for path, text in after.pages.items() if before.pages.get(path) == text
        and path in baseline.texts and path in candidate.texts and baseline.texts[path] == candidate.texts[path]
    }
    introduced, inherited, unknown = [], [], []
    for item in candidate.mismatches:
        if current_only:
            unknown.append(item)
            continue
        if bound_pair and item.path in unchanged:
            inherited.append(item)
            continue
        remaining = _row_mismatches(item) if item.difference.reason == "obsolete-section" else ()
        earlier = by_section.get(obligation(item), absent.get(item.path))
        comparable = baseline.covers(item)
        if comparable and (
            item in debt or _partial_repair(item, earlier)
            or (remaining and len(set(remaining)) == len(remaining) and all(r in debt for r in remaining))
        ):
            # An independently proven new mismatch can survive damaged head
            # metadata. Carrying debt or claiming a repair requires both owners.
            (inherited if bound_pair else unknown).append(item)
        elif comparable or (
            item.path not in prior_owners and (
                before.rules[0].complete if item.kind in _SOURCE_KINDS
                else before.views.proves_absent(item.kind, item.path)
            )
        ):
            introduced.append(item)
        else:
            unknown.append(item)
    # A repair of one mixed table is independent of another on the same page.
    # Page-wide damage, such as a missing page, cannot resolve any of them.
    outstanding = {obligation(item) for item in candidate.mismatches}
    whole_page = {item.path for item in candidate.mismatches if not item.difference.heading_path}
    unresolved = {path for path, _, _ in outstanding}
    resolved = tuple(
        item for item in baseline.mismatches
        if bound_pair and baseline.covers(item) and candidate.covers(item) and item.path not in whole_page
        and obligation(item) not in outstanding
        and (item.path, item.difference.locator, None) not in outstanding
        and (item.difference.heading_path or item.path not in unresolved)
    )
    # A sync that is due for another page also records the owners of these.
    unsaved = {path for path, reasons in candidate.limited.items() if reasons == {_UNRECORDED}} if introduced else set()
    if unsaved:
        candidate = replace(candidate, evidence=candidate.without(unsaved), limited={
            path: reasons for path, reasons in candidate.limited.items() if path not in unsaved
        })
    rules = (*mapping.rules, *before.rules, *after.rules, baseline.evidence, candidate.evidence)
    reaches = _reaches_wiki(snapshots, wiki_dir) or before.pages != after.pages
    # The base must have had the same reasons. In particular, a change can drop
    # the record of a page's owner without any effect on the page.
    unrecorded = {path for path, bound in mapping.base.bindings.items() if not bound}
    settled = {
        path for path, reasons in candidate.limited.items() if not reaches or path in unchanged
        and reasons <= baseline.limited.get(path, frozenset()) | ({_UNRECORDED} if path in unrecorded else set())
    }
    caused, older = _attribute_gaps(snapshots, wiki_dir, reaches, rules, after, candidate, settled, unchanged, edited)
    return ContentVerification(
        mapping, tuple(introduced), tuple(inherited), tuple(unknown), resolved, rules,
        (mapping.binding, *mapping.analysis, *before.views.analysis, *after.views.analysis,
         language_coverage(snapshots.head), file_coverage(snapshots.head)),
        before.views.flow_verification, after.views.flow_verification, caused, older, reaches,
    )

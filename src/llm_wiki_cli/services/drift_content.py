"""Verify generated Markdown inside a pair of immutable drift snapshots.

The committed base supplies rendering policy. Neither its Markdown nor the
candidate's manifest is an oracle for the expected content of a live page.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass, replace
from pathlib import Path

from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_storage import MAX_OBJECT_BYTES, KnowledgeStorageError
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.source_retirement import SOURCE_MEMBER_REMOVED_HEADER
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME, SyncManifest, TOMBSTONE_SOURCE_MISSING
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, collect_wiki_pages

from .change_selection import _safe_diff_path
from .drift_comparison import SectionDifference, compare_page
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_lookups import LookupLimits
from .drift_mapping import EndpointMapping, SectionImpact, map_affected_sections
from .drift_owners import OwnedPage, _generator_inventory
from .drift_projection import accepted_source_depth, project_sources
from .drift_python import PythonExport
from .drift_reachability import GraphLimits
from .drift_sections import _wiki_root
from .drift_snapshots import DriftEndpoint, DriftSnapshots
from .drift_traversal import FlowVerification
from .drift_view_projection import ViewProjection, project_views
from .drift_views import ViewPage
from .knowledge_orchestration import runtime_generation_options

_SOURCE_KINDS = {PageKind.MODULES, PageKind.ENTITIES}
_ENTRY_KINDS = {PageKind.FLOWS, PageKind.WORKFLOWS}
_OTHER_KINDS = {PageKind.GUIDES, PageKind.INFRASTRUCTURE}
_ERRORS = (ValueError, KeyError, TypeError, OSError, RecursionError, OverflowError)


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

    @property
    def complete(self) -> bool:
        return all(rule.complete for rule in self.rules)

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
    return _Expected({**modules.pages, **views.pages}, owners, views, (modules.evidence, views.evidence))


def _retired_content(
    path: str, text: str, owner: OwnedPage | ViewPage, prior: _Wiki, wiki: _Wiki,
) -> bool:
    """A marker alone cannot retire a live page or prove the old identity.

    Sync marks a page for a missing file or for one removed declaration. The
    tombstone it records has to account for either.
    """
    if (not isinstance(owner, OwnedPage) or not text.startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER))
            or not prior.manifest or not wiki.manifest):
        return False
    old = prior.manifest.page_source_mappings.get(path)
    basis = prior.manifest.evidence_baselines.get(path)
    tombstone = wiki.manifest.tombstones.get(path)
    return bool(
        old and old.source_path == owner.source and old.entity_name == owner.symbol
        and old.occurrence == owner.occurrence and old == wiki.manifest.page_source_mappings.get(path)
        and basis and tombstone and tombstone.reason == TOMBSTONE_SOURCE_MISSING
        and tombstone.last_valid_basis == basis.basis
    )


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
    unbound: Set[str] = frozenset(),
    previous: Mapping[str, str] | None = None,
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
    if unowned:
        gaps.add("Changed generated destinations without a verified owner: " + ", ".join(sorted(unowned)))
    if len(paths) > limits.pages:
        gaps.add("Generated page inspection budget exhausted")
    if wiki.root is not None:
        session = StorageReadSession(wiki.root, max_bytes=limits.bytes)
        try:
            with session.phase():
                for path in paths[:limits.pages]:
                    owner = retired.get(path) or expected.owners.get(path)
                    if owner is None:
                        gaps.add(f"Missing generated owner for {path}")
                        continue
                    text = None
                    if path in wiki.pages:
                        remaining = min(limits.bytes // 2, limits.expanded_bytes) - session.bytes_read
                        if remaining <= 0:
                            gaps.add("Generated content byte budget exhausted")
                            break
                        try:
                            raw = session.read(path, min(remaining, MAX_OBJECT_BYTES))
                            text = decode_markdown_bytes(raw)
                        except (KnowledgeStorageError, ValueError):
                            gaps.add(f"Unsafe, unreadable or over-budget Markdown at {path}")
                            continue
                    if path in retired:
                        if text is not None and not _retired_content(path, text, owner, prior, wiki):
                            # Use the same structural commitment as for a missing
                            # page. The surviving prose is not part of the proof.
                            current = compare_page(kind=owner.kind, locator=owner.locator,
                                                   expected=text, actual=None)
                            gaps.update(f"{path}: {reason}" for reason in current.limitations)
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
                    result = compare_page(
                        kind=owner.kind, locator=owner.locator,
                        expected=expected.pages[path], actual=text,
                        previous=previous.get(path) if previous is not None else None,
                        previous_actual=previous_actual.get(path) if previous_actual is not None else None,
                        excluded_headings=excluded,
                        index_rows={title: partial.get(title, frozenset())
                                    for title in split} if owner.kind is PageKind.INDEX else None,
                    )
                    differences.extend(_difference(owner, delta) for delta in result.differences)
                    if path in unbound and not result.differences:
                        # A mismatch explains a missing owner. A page that is
                        # already current shows that its metadata was not saved.
                        gaps.add(f"Current page without a recorded owner at {path}")
                    if result.limitations:
                        gaps.update(f"{path}: {reason}" for reason in result.limitations)
                    else:
                        checked[path] = omitted
                        # Reuse the same bounded, verified base read to distinguish
                        # a pre-existing example from newly disguised stale rows.
                        if scope == "base" and text is not None:
                            observed[path] = text
            session.recheck()
        except _ERRORS:
            # Nothing from an unverified read phase can establish a verdict.
            checked.clear()
            differences.clear()
            observed.clear()
            gaps.add("Generated page inspection or recheck failed")
    row = request.row(
        rule, observed=len(paths), emitted=len(checked), reason="; ".join(sorted(gaps)) or None,
        recovery="Restore unambiguous committed page ownership and repeat verification" if gaps else None,
    )
    return _Inspection(checked, tuple(differences), RuleFacts(
        rule, "1", (request,), (row,), limitations=tuple(gaps),
    ), observed, expected.views.index_omissions)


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
    retained = frozenset(
        owner.source_path for owner in prior.manifest.page_source_mappings.values() if owner.scope == "module"
    ) if prior.manifest else frozenset()
    before = _expected_content(
        snapshots.base, mapping.base, "base", retained, prior=snapshots.base,
        wiki_dir=wiki_dir, wiki=prior, limits=lookup_limits,
    )
    basis = wiki if current_only else prior
    previous_endpoint = snapshots.head if current_only else snapshots.base
    survivors = retained.union(_generator_inventory(previous_endpoint.accepted, retained))
    after = _expected_content(
        snapshots.head, mapping.head, "head", survivors, prior=previous_endpoint,
        wiki_dir=wiki_dir, wiki=basis, limits=lookup_limits,
    )
    retired: dict[str, OwnedPage | ViewPage] = {}
    prior_owners = {} if current_only else before.owners
    for path, owner in prior_owners.items():
        if isinstance(owner, OwnedPage):
            if path not in after.owners and after.rules[0].complete and snapshots.head.accepted.admission.complete:
                retired[path] = owner
        elif owner.kind in _ENTRY_KINDS and after.views.proves_absent(owner.kind, path):
            retired[path] = owner

    # Split the same obligations on both sides, even if only one endpoint
    # has a partial roster. Unknown rows cannot establish debt or a repair.
    split = frozenset(before.views.index_omissions).union(after.views.index_omissions)
    baseline = _inspect_content("base", prior, before, limits=lookup_limits, split=split,
                                prior=prior, retired={}, unowned=set())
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
    candidate = _inspect_content(
        "head", wiki, after, limits=lookup_limits, prior=prior, retired=retired, split=split,
        previous=None if current_only else before.pages, previous_actual=None if current_only else baseline.observed,
        unowned=changed - after.owners.keys() - retired.keys() - migrated,
        unbound=unbound if mapping.head.lookup.evidence.complete else frozenset(),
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
    introduced, inherited, unknown = [], [], []
    for item in candidate.mismatches:
        if current_only:
            unknown.append(item)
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
    return ContentVerification(
        mapping, tuple(introduced), tuple(inherited), tuple(unknown), resolved,
        (*mapping.rules, *before.rules, *after.rules, baseline.evidence, candidate.evidence),
        (mapping.binding, *mapping.analysis, *before.views.analysis, *after.views.analysis,
         language_coverage(snapshots.head)),
        before.views.flow_verification, after.views.flow_verification,
    )

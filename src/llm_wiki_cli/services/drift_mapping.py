"""Join committed source facts to candidate wiki sections, without deciding drift.

Use only inside open_drift_snapshots. A source-derived destination is independent
of a claim in a committed wiki. Even an exact locator match says nothing about
the contents of the section.
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Set
from dataclasses import dataclass, replace
from functools import cache

from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.sync_manifest import ManifestPageSource, SyncManifest
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind

from . import bootstrap_runtime as generator
from .change_selection import _safe_diff_path
from .domain_pack import CODE_DOCS_PACK, using_pack
from .drift_dependencies import compare_dependencies
from .drift_dependents import EndpointDependents, discover_dependents
from .drift_evidence import Collector
from .drift_facts import FactChange, RuleFacts, SourceFact
from .drift_history import HistoricalProof, prove_history
from .drift_lookups import LookupLimits
from .drift_openapi import compare_openapi
from .drift_owners import EndpointOwnership, OwnedPage, OwnedSection, _generator_inventory, build_page_ownership
from .drift_python import PythonExport, compare_python
from .drift_reachability import GraphLimits, Owner
from .drift_sections import (
    ObservedSection, OwnerFailure, RecordedOwnership, SectionDiscovery, discover_sections, read_recorded_ownership,
)
from .drift_snapshots import DriftEndpoint, DriftSnapshots, DriftSource
from .drift_views import ViewDiscovery, ViewPage, discover_views, paired_workflow_rosters
from .sync_transitions import continued_owners

_EDGES = {"boundary-edge", "conditional-edge", "optional-edge"}
_SOURCE = _EDGES | {"python-module", "python-api", "unresolved-import"}


@dataclass(frozen=True)
class PageTarget:
    """A missing projection or observation is meaningful only with its coverage."""

    source: str
    path: str
    expected: OwnedPage | None
    observed: tuple[ObservedSection, ...]

    @property
    def kind(self) -> PageKind:
        return self.expected.kind if self.expected else PageKind(self.observed[0].page_kind)

    @property
    def uid(self) -> str | None:
        return self.observed[0].uid if self.observed else None

    @property
    def matches(self) -> tuple[tuple[OwnedSection, ObservedSection | None], ...]:
        """Match exact coordinates. Retired and additional sections stay in observed."""
        if self.expected is None:
            return ()
        candidates = {(s.locator, s.heading_path): s for s in self.observed}
        return tuple((s, candidates.get((s.locator, s.heading_path))) for s in self.expected.sections)


@dataclass(frozen=True)
class EndpointMapping:
    sha: str
    paths: frozenset[str]
    targets: tuple[PageTarget, ...]
    lookup: SectionDiscovery
    views: ViewDiscovery
    manifest: SyncManifest | None
    uncertain_providers: frozenset[Owner]
    unread: frozenset[str] = frozenset()
    managed: Mapping[str, str] | None = None  # Flow and workflow pages with a source in the accepted record.

    @property
    def bindings(self) -> dict[str, bool]:
        """Whether committed metadata assigns each projected page to its current source."""
        return {
            **{target.path: bool(target.observed) for target in self.targets if target.expected},
            **{page.path: bool(page.sections) for page in self.views.pages if page.source},
        }


@dataclass(frozen=True)
class FactImpact:
    """Direct destinations. The endpoint also carries the shared indirect work."""

    rule: str
    change: FactChange
    before: tuple[PageTarget | ViewPage, ...]
    after: tuple[PageTarget | ViewPage, ...]


@dataclass(frozen=True)
class SectionImpact:
    """Destinations to inspect, under `rules`, and what is known about each.

    A missing binding is a gap in the mapping. Only a comparison can tell an
    outdated page from a current one whose metadata was left behind.
    """

    base: EndpointMapping
    head: EndpointMapping
    changes: tuple[FactImpact, ...]
    identities: tuple[tuple[PageTarget, PageTarget], ...]
    rules: tuple[RuleFacts, ...]
    binding: RuleFacts
    history: HistoricalProof
    # What the static graphs could not resolve. A gap widens the scope in rules.
    analysis: tuple[RuleFacts, ...]

    @property
    def complete(self) -> bool:
        return all(facts.complete for facts in (*self.rules, self.binding))


def _paths(change: FactChange, fact: SourceFact) -> tuple[str, ...]:
    # Only module facts use source-relative coordinates. A repository-relative
    # export or lockfile can have the same spelling as an unrelated source.
    if change.category in _EDGES:
        return fact.source, json.loads(fact.value)["target"]
    return (fact.source,) if change.category in _SOURCE else ()


def _join(
    owners: EndpointOwnership, paths: frozenset[str], lookup: SectionDiscovery,
) -> tuple[PageTarget, ...]:
    by_page: dict[str, list[ObservedSection]] = defaultdict(list)
    for section in lookup.sections:
        if section.page_kind in (PageKind.MODULES.value, PageKind.ENTITIES.value):
            by_page[section.path].append(section)

    targets = []
    for path in sorted(paths):
        for page in owners.pages.get(path, ()):
            rows = by_page.get(page.path, [])
            if rows:
                first = rows[0]
                # A vacated slug can be used by a completely different owner.
                # A retained page is a previous observation, never a live match.
                if (not first.retained and first.source == path and first.page_locator == page.locator
                        and (first.entity_name, first.occurrence) == (page.symbol, page.occurrence)):
                    by_page.pop(page.path)
                else:
                    rows = []
            targets.append(PageTarget(path, page.path, page, tuple(rows)))
    # Include stale coordinates and tombstones even for a removed source.
    targets.extend(PageTarget(rows[0].source, path, None, tuple(rows))
                   for path, rows in sorted(by_page.items()))
    return tuple(targets)


def _bindings(base: EndpointMapping, head: EndpointMapping) -> RuleFacts:
    """Count the projected pages that committed metadata assigns to the same owner.

    Metadata describes the last refresh, so a page that is new, moved or reused
    since then has no match. Its sections cannot be attributed yet.
    """
    rule = "section-binding"
    recovery = "Refresh the wiki to record the current owner of each page"
    collectors, rows = [], []
    for scope, side in (("base", base), ("head", head)):
        request = Collector("page-binding", scope)
        collectors.append(request)
        if not side.lookup.evidence.complete:
            rows.append(request.unavailable(rule, "Incomplete committed section lookup", recovery))
            continue
        bound = side.bindings.values()
        gap = not all(bound)
        rows.append(request.row(
            rule, observed=len(bound), emitted=sum(bound),
            reason="Projected destinations have no matching committed owners" if gap else None,
            recovery=recovery if gap else None,
        ))
    return RuleFacts(rule, "1", tuple(collectors), tuple(rows))


_Moves = Set[tuple[ManifestPageSource, ManifestPageSource]]


def _moves(manifest: SyncManifest | None, source: DriftSource) -> _Moves:
    """Ask the planner of a sync which files and classes of the base are at another place.

    A file can define a class more than once. All of its definitions move together.
    """
    if manifest is None:
        return frozenset()
    try:
        with using_pack(CODE_DOCS_PACK):
            inventory = _generator_inventory(source, frozenset(manifest.sources))
            maps = generator._prepare_bootstrap_page_maps(inventory)
            origins = continued_owners(
                manifest, inventory, module_page_map=maps.module_page_map,
                entity_occurrence_page_map=maps.entity_occurrence_page_name_cache,
                source_content_hashes=source.snapshot.captured_content_hashes,
            )
    except (KeyError, TypeError, ValueError, OSError):
        return frozenset()  # A sync refuses this commit, and nothing corroborates a move.
    return {(_declared(old.source_path, old.entity_name), _declared(new.source_path, new.entity_name))
            for new, old in origins.items()}


def _declared(source: str, name: str | None) -> ManifestPageSource:
    """Name a file, or all definitions of one class in a file."""
    return ManifestPageSource("module", source) if name is None else ManifestPageSource("entity", source, name, 1)


def _identities(
    base: EndpointMapping, head: EndpointMapping, python: RuleFacts, gaps: set[str], planned: Callable[[], _Moves],
) -> tuple[tuple[PageTarget, PageTarget], ...]:
    """Pair governed observations only if provenance corroborates continuity."""
    moves = set()
    for change in python.changes:
        if change.before and change.after and change.before.source != change.after.source:
            symbol = (json.loads(change.before.value)["symbol"].split(".")[0]
                      if change.category == "python-api" else None)
            moves.add((change.before.source, change.after.source, symbol))
    previous = {t.uid: t for t in base.targets if t.uid is not None}
    pairs = []
    for target in head.targets:
        if target.uid is None or target.uid not in previous:
            continue
        old = previous[target.uid]
        before, after = old.observed[0], target.observed[0]
        if ((before.page_kind, before.entity_name) != (after.page_kind, after.entity_name)
                or (old.source != target.source
                    and (old.source, target.source, before.entity_name) not in moves
                    and (old.source, target.source, None) not in moves)
        ) and (_declared(old.source, before.entity_name), _declared(target.source, after.entity_name)) not in planned():
            # The ledger keeps every name for one identity, so whoever has this
            # name has the identity. Only a new name needs a verified move.
            if after.page_locator.casefold() not in base.lookup.names.get(target.uid, ()):
                gaps.add("Governance identity changed owner without a verified move")
        else:
            pairs.append((old, target))
    return tuple(pairs)


def _destinations(endpoint: EndpointMapping):
    by_path: dict[str, list[PageTarget]] = defaultdict(list)
    by_name: dict[tuple[str, str | None], list[PageTarget]] = defaultdict(list)
    for target in endpoint.targets:
        by_path[target.source].append(target)
        name = target.expected.symbol if target.expected else target.observed[0].entity_name
        by_name[target.source, name].append(target)
    by_source = {source: tuple(group) for source, group in by_path.items()}
    api = tuple(p for p in endpoint.views.pages if p.kind in {PageKind.API_CONTRACTS, PageKind.INDEX})
    dependencies = tuple(p for p in endpoint.views.pages if p.kind in {
        PageKind.DEPENDENCIES, PageKind.LOAD_ORDER, PageKind.INDEX,
    })

    def select(change: FactChange, fact: SourceFact | None) -> tuple[PageTarget | ViewPage, ...]:
        if fact is None:
            return ()
        paths = _paths(change, fact)
        if not paths:
            return api if change.category.startswith("openapi-") else dependencies
        if change.category == "python-api":
            symbol = json.loads(fact.value)["symbol"].split(".")[0]
            return (*by_name.get((fact.source, None), ()), *by_name.get((fact.source, symbol), ()))
        direct = by_source.get(paths[0], ())
        if len(paths) == 2:
            return direct + by_source.get(paths[1], ()) + dependencies
        return direct

    return select


def _selects_alike(endpoint: DriftEndpoint) -> bool:
    """Whether the accepted and the endpoint's own controls admit the same inputs."""
    def inputs(source: DriftSource) -> tuple:
        snapshot = source.snapshot
        return source.admission.paths.keys(), {
            path: value for path, value in snapshot.captured_content_hashes.items()
            if snapshot.captured_input_kinds.get(path) != ("selection",)
        }

    return endpoint.accepted is endpoint.proposed or inputs(endpoint.accepted) == inputs(endpoint.proposed)


def map_affected_sections(
    snapshots: DriftSnapshots, *, wiki_dir: str = DEFAULT_LAYOUT.wiki_dir,
    public_api: Iterable[PythonExport] = (), boundaries: Mapping[str, str] | None = None,
    manifests: Iterable[str] = (), lockfiles: Iterable[str] = (),
    page_size: int = 100, lookup_limits: LookupLimits = LookupLimits(),
    graph_limits: GraphLimits = GraphLimits(),
    changed_pages: frozenset[str] = frozenset(),
    full_scope: bool = False,
    verify_unbound_inventory: bool = False,
) -> SectionImpact:
    """Discover candidates on both endpoints under the accepted source policy.

    Keep each rule's evidence separate so a missing response cannot be hidden
    by a complete response from another rule. No checkout or helper writes.
    """
    if wiki_dir != ".":
        wiki_dir = _safe_diff_path(wiki_dir)
    python = compare_python(snapshots, public_api=public_api)
    dependencies = compare_dependencies(
        snapshots, boundaries=boundaries, manifests=manifests, lockfiles=lockfiles,
    )
    api = compare_openapi(snapshots)
    facts = (python, dependencies, api)
    failures: dict[str, OwnerFailure] = {}

    def read_owners(scope: str, endpoint: DriftEndpoint) -> RecordedOwnership | None:
        def remember(failure: OwnerFailure) -> None:
            failures[scope] = failure

        return read_recorded_ownership(endpoint, wiki_dir, limits=lookup_limits, on_failure=remember)

    prior = read_owners("base", snapshots.base)
    # Restoring only metadata can expose stale pages. Content verification
    # needs a full scan without a baseline, but a mapping-only query must
    # still distinguish global dependency changes from affected sources.
    full_scope = full_scope or (verify_unbound_inventory and prior is None)
    current = read_owners("head", snapshots.head)
    owners = build_page_ownership(snapshots, retained_paths=prior.modules if prior else frozenset(),
                                  recorded_paths=current.modules if current else None)
    seeds = set(owners.changed_paths)
    if full_scope:
        # A writer owes a fresh snapshot, including pages whose owners
        # changed before this range. Seed both sides to retain old selectors.
        seeds.update(owners.base.pages)
        seeds.update(owners.head.pages)
    if changed_pages:
        # A wiki-only repair or regression must also inspect the owning
        # source, even if the candidate drops its provenance altogether.
        seeds.update(page.source for side in (owners.base, owners.head)
                     for pages in side.pages.values() for page in pages if page.path in changed_pages)
        if prior:
            seeds.update(prior.occupants(changed_pages))
    # Keep each side's gaps apart. A gap at the base is older than the change.
    gaps: set[str] = set()
    sides: dict[str, set[str]] = {"base": set(), "head": set()}
    global_change = bool(snapshots.base.changed_controls or snapshots.head.changed_controls)
    if not (_selects_alike(snapshots.base) and _selects_alike(snapshots.head)):
        # The target can change its selection after this change branched off.
        proposed = snapshots.changed_paths.intersection(
            (*snapshots.base.changed_controls, *snapshots.head.changed_controls))
        (gaps if proposed else sides["base"]).add(
            "Selection controls changed, review proposed ownership separately")
    for rule in facts:
        for change in rule.changes:
            if change.category not in _SOURCE:
                global_change = True
            for fact in (change.before, change.after):
                if fact and change.category in _SOURCE:
                    # The other end of an import needs an inbound-table check.
                    # It is not itself a changed provider for all its clients.
                    seeds.add(fact.source)
    global_change |= full_scope or any(not path.startswith(("modules/", "entities/")) for path in changed_pages)
    dependents = discover_dependents(snapshots, seeds=seeds, limits=graph_limits)
    # Even absent files may have old provenance or surviving tombstones on the
    # opposite endpoint. Read both generations with the same union of selectors.
    selected = dependents.base.paths | dependents.head.paths | seeds
    # Expanding a global input change to all source files still yields an
    # empty selection in an infrastructure-only checkout. Its index matters.
    if not selected:
        global_change |= (snapshots.base.accepted.snapshot.captured_content_hashes
                          != snapshots.head.accepted.snapshot.captured_content_hashes)
    selectors = set(selected)
    if prior and prior.manifest and current and current.manifest:
        # A manifest can remember a file whose page and index entry are gone.
        global_change |= prior.manifest.generation_inputs != current.manifest.generation_inputs
    inspect_wiki = bool(selected or global_change or dependents.base.flows or dependents.head.flows)
    rosters, moved_workflows = paired_workflow_rosters(snapshots) if inspect_wiki else ({}, set())

    history = prove_history(snapshots, wiki_dir=wiki_dir, limits=lookup_limits, prior=prior, current=current)
    gaps.update(history.limitations)

    def views_for(
        scope: str, endpoint: DriftEndpoint, affected: EndpointDependents, recorded: RecordedOwnership | None,
    ) -> ViewDiscovery:
        return discover_views(
            endpoint, affected, wiki_dir=wiki_dir, scope=scope, limits=lookup_limits, recorded=recorded,
            global_change=global_change or bool(selected and not affected.paths),
            workflows=rosters.get(scope), moved_workflows=moved_workflows,
        )

    # A formerly unbound package script can share an entry with its old
    # script page. Keep this proof out of source selection and storage reads.
    view_basis = prior
    if prior and history.bindings:
        sources, entries = dict(prior.sources), dict(prior.flow_entries)
        for path, entry in history.bindings.items():
            if path not in history.moves.values() or prior.source_at(path) or path in entries:
                gaps.add(f"Conflicting historical entry at {path}")
                continue
            sources[portable_path_key(path)] = entry[0]
            entries[path] = entry
        view_basis = replace(prior, sources=sources, flow_entries=entries)
    old_views = views_for("base", snapshots.base, dependents.base, view_basis)
    new_views = views_for("head", snapshots.head, dependents.head, current)
    # A previous occupant may have disappeared before this range even began.
    # Head metadata may add lookups, never change the projection or remove work.
    destinations = {page.path for side in (owners.base, owners.head) for path in selected
                    for page in side.pages.get(path, ())}
    destinations.update(p.path for views in (old_views, new_views) for p in views.pages if p.source)
    for recorded in (prior, current):
        if recorded:
            selectors.update(recorded.occupants(destinations))

    def capture(
        scope: str, endpoint: DriftEndpoint, affected: EndpointDependents, projected: EndpointOwnership,
        views: ViewDiscovery,
    ) -> EndpointMapping:
        recorded = prior if scope == "base" else current
        lookup = discover_sections(
            endpoint, sorted(selectors), wiki_dir=wiki_dir, scope=scope, rule="section-" + scope,
            page_size=page_size, limits=lookup_limits,
            recorded=recorded or failures.get(scope),
        )
        manifest = recorded.manifest if recorded else None
        accepted = prior or current
        return EndpointMapping(endpoint.sha, affected.paths, _join(projected, selected, lookup),
                               lookup, views, manifest, affected.uncertain_providers, projected.unread,
                               accepted.managed if accepted else None)

    base = capture("base", snapshots.base, dependents.base, owners.base, old_views)
    head = capture("head", snapshots.head, dependents.head, owners.head, new_views)
    for scope, recorded, side in (("base", prior, base), ("head", current, head)):
        if inspect_wiki and not recorded:
            sides[scope].add("Committed ownership unavailable")
        elif selectors and recorded and (not side.lookup.snapshot
                                         or side.lookup.snapshot.manifest_hash != recorded.manifest_hash):
            sides[scope].add("Page retention could not be bound to the committed section lookup")
    identities = _identities(base, head, python, gaps, cache(lambda: _moves(base.manifest, snapshots.head.accepted)))
    before, after = _destinations(base), _destinations(head)
    changes = tuple(
        FactImpact(rule.rule, change, before(change, change.before), after(change, change.after))
        for rule in facts for change in rule.changes
    )
    requests = (Collector("section-join", "base"), Collector("section-join", "head"),
                Collector("section-join", "base/head"))
    rows = tuple(
        request.row(
            "section-mapping", observed=None if reasons else count, emitted=count,
            reason=", ".join(sorted(reasons)) or None,
            recovery="Verify source selection and committed wiki ownership" if reasons else None,
        ) for request, reasons, count in zip(
            requests, (sides["base"], sides["head"], gaps), (len(base.targets), len(head.targets), len(identities)),
        )
    )
    joined = RuleFacts("section-mapping", "2", requests, rows, limitations=(*gaps, *sides["base"], *sides["head"]))
    return SectionImpact(base, head, changes, identities, (
        *facts, owners.evidence, dependents.scope, base.lookup.evidence, head.lookup.evidence,
        base.views.evidence, head.views.evidence, joined,
    ), _bindings(base, head), history, (dependents.evidence,))

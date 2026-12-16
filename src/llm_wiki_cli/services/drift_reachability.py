"""Find candidate flow projections in two captured static call graphs.

Use inside open_drift_snapshots. A root is a candidate for inspection, never
a claim of runtime execution or a finding about the contents of a page.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest

from .drift_evidence import Collector, discovery_evidence
from .drift_facts import RuleFacts
from .drift_snapshots import DriftSnapshots, DriftSource
from .entrypoints import (
    entry_points_from_detailed_observations, get_detailed_entry_points, read_console_scripts,
)
from .extraction_service import _caller_components, resolve_call_observations

Owner = tuple[str, str]  # source-relative path and qualified symbol
_MAX_NODES = 100_000
_MAX_EDGES = 250_000


@dataclass(frozen=True)
class GraphLimits:
    """Admission caps per endpoint, counting declarations and call occurrences."""

    nodes: int = _MAX_NODES
    edges: int = _MAX_EDGES

    def __post_init__(self):
        for value, maximum in ((self.nodes, _MAX_NODES), (self.edges, _MAX_EDGES)):
            if type(value) is not int or not 1 <= value <= maximum:
                raise ValueError(f"Expected a graph limit from 1 to {maximum}")


@dataclass(frozen=True)
class CallSite:
    """Preserve even identical observations as separate occurrences."""

    caller: Owner
    target: Owner | None
    kind: str
    line: int | None
    digest: str
    occurrence: int
    uncertain: bool


@dataclass(frozen=True)
class FlowRoot:
    owner: Owner | None
    category: str
    entry_id: str


@dataclass(frozen=True)
class EndpointImpact:
    """Inspect both sides of moves separately. Never join on bare names or slugs.

    Conservative seeds include unchanged inventory records in changed files.
    The inventory does not commit to entire callable bodies. Uncertain roots
    may also have an independently established path to a seed.
    """

    seeds: frozenset[Owner]
    conservative: frozenset[Owner]
    affected: frozenset[Owner]
    roots: tuple[FlowRoot, ...]
    uncertain_roots: tuple[FlowRoot, ...]
    ambiguous_owners: frozenset[Owner]
    calls: tuple[CallSite, ...]


@dataclass(frozen=True)
class FlowImpact:
    base: EndpointImpact
    head: EndpointImpact
    evidence: RuleFacts


@dataclass
class _Graph:
    source: DriftSource
    records: dict[Owner, str | None] = field(default_factory=dict)
    ambiguous: set[Owner] = field(default_factory=set)
    entries: tuple[FlowRoot, ...] = ()
    calls: tuple[CallSite, ...] = ()
    admitted: bool = False


def _declarations(inventory: dict):
    for path, data in inventory.items():
        # A class may be an internal constructor target in its own right.
        for cls in data.get("classes", []):
            yield (path, cls["name"]), {k: v for k, v in cls.items() if k != "methods"}
        if data.get("main_block") and not data.get("main_block_calls"):
            yield (path, "__main__"), {}
        for symbol, record, _ in _caller_components(data):
            file = record.get("source_file", path) if data.get("language") == "go" else path
            yield (file, symbol), record


def _sites(graph: _Graph, observations: list[dict]) -> tuple[CallSite, ...]:
    counts: Counter[str] = Counter()
    sites = []
    for edge in observations:
        caller = edge["from"]["file"], edge["from"]["symbol"]
        to = edge["to"]
        target = (to["file"], to["symbol"]) if to["file"] else None
        kind = edge["kind"]
        uncertain = (
            caller not in graph.records or caller in graph.ambiguous
            or (kind == "internal" and (target not in graph.records or target in graph.ambiguous))
            or kind not in {"external", "internal"}
        )
        digest = sha256_digest(compact_bytes(edge))
        counts[digest] += 1
        sites.append(CallSite(caller, target, kind, edge["line"], digest, counts[digest], uncertain))
    return tuple(sorted(sites, key=lambda site: (site.digest, site.occurrence)))


def _capture(
    source: DriftSource, scope: str, rule: str, limits: GraphLimits,
    collectors: list[Collector], coverage: list[dict],
) -> _Graph:
    nodes = Collector("calls", scope + "/owners", limits.nodes, limits.nodes)
    calls = Collector("calls", scope + "/edges", limits.edges, limits.edges)
    discovery = Collector("discovery", scope + "/entries")
    collectors.extend(source.admission.collectors(scope=scope))
    collectors.extend((nodes, discovery, calls))
    coverage.extend(source.admission.evidence(rule, scope=scope))

    graph = _Graph(source)
    inventory = source.inventory.inventory
    # Count before resolving any calls. Do not select an arbitrary prefix of
    # an over-budget graph, which would make results depend on input order.
    expected = 0
    count = 0
    for owner, record in _declarations(inventory):
        count += 1
        if count > limits.nodes:
            coverage.append(nodes.exhausted(rule, emitted=0))
            for request in (discovery, calls):
                coverage.append(request.unavailable(
                    rule, "Owner inventory exceeds graph budget", "Repeat within owner budget",
                ))
            return _Graph(source)
        expected += len(record.get("calls", []))
        if owner in graph.records:
            graph.ambiguous.add(owner)
        graph.records[owner] = None
    coverage.append(nodes.row(
        rule, observed=count, emitted=count,
        reason="Ambiguous callable owners" if graph.ambiguous else None,
        recovery="Disambiguate declaration ownership" if graph.ambiguous else None,
    ))

    if expected > limits.edges:
        coverage.append(calls.exhausted(rule, observed=expected, emitted=0))
        coverage.append(discovery.unavailable(
            rule, "Call inventory exceeds graph budget", "Repeat within call budget",
        ))
        return graph

    snapshot = source.snapshot
    details = get_detailed_entry_points(
        inventory, root=snapshot.root, include_plugins=False,
        console_scripts=read_console_scripts(str(snapshot.root), source_snapshot=snapshot),
    )
    row = discovery_evidence(rule, discovery, details, scope=discovery.source)
    graph.entries = tuple(
        FlowRoot((e["file"], e["symbol"]) if e["file"] else None, e["category"], e["id"])
        for e in entry_points_from_detailed_observations(details)
    )
    if row["status"] == "complete" and any(e.owner not in graph.records for e in graph.entries):
        row.update(status="partial", reason="Missing entry owner", recovery="Resolve entry ownership")
    coverage.append(row)

    for owner, record in _declarations(inventory):
        if owner not in graph.ambiguous:
            graph.records[owner] = sha256_digest(compact_bytes(record))
    result = resolve_call_observations(inventory)
    rows = result["observations"]
    totals = result["coverage"]
    if (result["schema_version"] != "llm-wiki-call-observations/v1"
            or totals["observed"] != expected or totals["emitted"] != len(rows)
            or totals["omitted"] != expected - len(rows) or len(rows) > expected
            or totals["truncated"] is not (len(rows) < expected)):
        coverage.append(calls.unavailable(
            rule, "Inconsistent call observations", "Repeat call resolution",
        ))
        return graph
    graph.calls = _sites(graph, rows)
    gaps = []
    if len(rows) < expected:
        gaps.append("Call observations omitted")
    if any(site.uncertain for site in graph.calls):
        gaps.append("Unresolved or ambiguous call owner")
    coverage.append(calls.row(
        rule, observed=expected, emitted=len(rows), reason=", ".join(gaps) or None,
        recovery="Resolve owners and repeat call collection" if gaps else None,
    ))
    graph.admitted = source.admission.complete and len(rows) == expected and row["status"] == "complete"
    return graph


def _walk(reverse: dict[Owner, set[Owner]], seeds: set[Owner]) -> frozenset[Owner]:
    seen = set(seeds)
    pending = list(seeds)
    while pending:
        for caller in reverse.get(pending.pop(), ()):
            if caller not in seen:
                seen.add(caller)
                pending.append(caller)
    return frozenset(seen)


def _impact(graph: _Graph, peer: _Graph) -> EndpointImpact:
    hashes = graph.source.snapshot.captured_content_hashes
    previous = peer.source.snapshot.captured_content_hashes
    # Changed resolutions can affect a caller even if its own bytes did not
    # change. Bind both ends of a deleted or added edge to its caller.
    changed = {site.caller for site in set(graph.calls) ^ set(peer.calls)}
    changed.update(e.owner for e in set(graph.entries) ^ set(peer.entries) if e.owner)
    changed.update(owner for owner, digest in graph.records.items()
                   if owner not in peer.records or peer.records[owner] != digest)
    changed.intersection_update(graph.records)
    candidates = {owner for owner in graph.records if hashes[owner[0]] != previous.get(owner[0])}
    seeds = candidates | changed
    # A missing batch or rejected graph cannot establish a deletion.
    precise = changed - graph.ambiguous - peer.ambiguous if graph.admitted and peer.admitted else set()
    reverse: dict[Owner, set[Owner]] = defaultdict(set)
    uncertain = set(graph.ambiguous)
    for site in graph.calls:
        if site.uncertain:
            uncertain.add(site.caller)
        elif site.kind == "internal" and site.target is not None:
            reverse[site.target].add(site.caller)
    affected = _walk(reverse, seeds - graph.ambiguous)
    unresolved = _walk(reverse, uncertain)
    return EndpointImpact(
        frozenset(seeds), frozenset(seeds - precise), affected,
        tuple(e for e in graph.entries if e.owner in affected),
        tuple(e for e in graph.entries if e.owner not in graph.records or e.owner in unresolved),
        frozenset(graph.ambiguous), graph.calls,
    )


def discover_flow_impact(
    snapshots: DriftSnapshots, *, rule: str, limits: GraphLimits = GraphLimits(),
) -> FlowImpact:
    """Find callers at any static distance using each accepted graph independently."""
    collectors: list[Collector] = []
    coverage: list[dict] = []
    base = _capture(snapshots.base.accepted, "base", rule, limits, collectors, coverage)
    head = _capture(snapshots.head.accepted, "head", rule, limits, collectors, coverage)
    before, after = _impact(base, head), _impact(head, base)
    limitations = tuple(
        f"{scope} includes conservative candidates without confirmed callable changes"
        for scope, side in (("base", before), ("head", after)) if side.conservative
    )
    evidence = RuleFacts(rule, "1", tuple(collectors), tuple(coverage), limitations=limitations)
    return FlowImpact(before, after, evidence)

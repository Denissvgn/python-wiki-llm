"""Find candidate flow projections in two captured static call graphs.

Use inside open_drift_snapshots. A root is a candidate for inspection, never
a claim of runtime execution or a finding about the contents of a page.
"""

from __future__ import annotations

import tomllib
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest

from .drift_callables import CallableProof, build_callable_owners
from .drift_dispatch import Dispatch, build_dispatch
from .drift_evidence import Collector, discovery_evidence
from .drift_facts import RuleFacts
from .drift_snapshots import DriftEndpoint, DriftSnapshots, DriftSource
from .entrypoints import (
    CATEGORY_PROCESS, entry_points_from_detailed_observations, get_detailed_entry_points,
)
from .extraction_service import _caller_components, resolve_call_observations
from .imports import build_module_path_resolver
from .python_calls import PythonCallContext, resolve_python_call_decision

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
    expression: str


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
    uncertain_dispatch: set[Owner] = field(default_factory=set)
    uncertain_providers: set[Owner] = field(default_factory=set)
    raw: dict[Owner, Owner] = field(default_factory=dict)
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


def _sites(
    graph: _Graph, observations: list[dict], dispatch: Dispatch, unproven: set[Owner],
) -> tuple[CallSite, ...]:
    counts: Counter[str] = Counter()
    sites = []
    for edge in observations:
        caller = edge["from"]["file"], edge["from"]["symbol"]
        caller = dispatch.callers.get((caller, edge["line"]), caller)
        to = edge["to"]
        target = (to["file"], to["symbol"]) if to["file"] else None
        kind = edge["kind"]
        if resolved := dispatch.resolve(edge):
            target, kind = resolved[0], "internal"
        uncertain = (
            caller not in graph.records or caller in graph.ambiguous
            or (kind == "internal" and (target not in graph.records or target in graph.ambiguous))
            or target in unproven
            or kind not in {"external", "internal"}
        )
        digest = sha256_digest(compact_bytes(edge))
        counts[digest] += 1
        sites.append(CallSite(caller, target, kind, edge["line"], digest, counts[digest],
                              uncertain, edge.get("name", "")))
    return tuple(sorted(sites, key=lambda site: (site.digest, site.occurrence)))


def _delegates(synthetic: dict[Owner, CallableProof], dispatch: Dispatch):
    """Keep implicit dispatch separate from the extractor's explicit call census."""
    for (owner, line), targets in dispatch.accesses.items():
        caller = dispatch.qualified.get((owner, line), owner)
        for declaration in targets:
            yield caller, dispatch.qualified[declaration], line, "property"
    for owner, proof in synthetic.items():
        if proof.kind != "guard":  # guard calls already have their own occurrences
            for target in proof.delegates:
                yield owner, target, proof.line, "construction"


def _qualified(inventory: dict, dispatch: Dispatch):
    for owner, record in _declarations(inventory):
        line = record.get("line", 0)
        if owner in dispatch.implementations and line != dispatch.implementations[owner]:
            continue
        yield dispatch.qualified.get((owner, line), owner), record


def _scripts(source: DriftSource, request: Collector, rule: str) -> tuple[list[dict], dict]:
    """Read only the selected root marker. The legacy script reader is best effort."""
    snapshot = source.snapshot
    marker = next((f for f in snapshot.package_markers if f.rel_path == "pyproject.toml"), None)
    if marker is None:
        return [], request.row(rule, observed=0, emitted=0)

    retry = "Verify static project.scripts declarations in pyproject.toml and repeat discovery"
    try:
        content = marker.abs_path.read_bytes()
        if sha256_digest(content) != snapshot.captured_content_hashes.get(marker.rel_path):
            return [], request.unavailable(rule, "Unverified pyproject.toml", retry)
        project = tomllib.loads(content.decode("utf-8")).get("project", {})
    except (OSError, ValueError, RecursionError):
        return [], request.unavailable(rule, "Unreadable or malformed pyproject.toml", retry)

    if not isinstance(project, dict) or not isinstance(project.get("scripts", {}), dict):
        return [], request.unavailable(rule, "Invalid project.scripts table", retry)
    declared = project.get("scripts", {})
    dynamic = project.get("dynamic", [])
    unknown = (not isinstance(dynamic, list) or "scripts" in dynamic
               or any(not isinstance(item, str) for item in dynamic))
    scripts = []
    for name, value in declared.items():
        if not name.strip() or not isinstance(value, str):
            continue
        module, _, attr = value.partition(":")
        module, attr = module.strip(), attr.strip()
        if all(part.isidentifier() for part in (*module.split("."), *attr.split("."))):
            scripts.append({"name": name, "module": module, "attr": attr})
    reason = None
    if unknown:
        reason = "Dynamic or unknown console scripts"
    elif len(scripts) != len(declared):
        reason = "Invalid console script declaration"
    return scripts, request.row(
        rule, observed=None if unknown else len(declared), emitted=len(scripts),
        reason=reason, recovery=retry if reason else None,
    )


def _selected_entry_owners(source: DriftSource) -> set[Owner] | None:
    """Include manifest-only and detector-only roots in mutation fallback."""
    scripts, row = _scripts(source, Collector("discovery", "dispatch/pyproject.toml"), "flow")
    if row["status"] != "complete":
        return None
    details = get_detailed_entry_points(
        source.inventory.inventory, root=source.snapshot.root, include_plugins=False, console_scripts=scripts,
    )
    return {(entry["file"], entry["symbol"]) for entry in entry_points_from_detailed_observations(details)
            if entry["file"]}


def _capture(
    endpoint: DriftEndpoint, scope: str, rule: str, limits: GraphLimits,
    collectors: list[Collector], coverage: list[dict],
) -> _Graph:
    source = endpoint.accepted
    nodes = Collector("calls", scope + "/owners", limits.nodes, limits.nodes)
    calls = Collector("calls", scope + "/edges", limits.edges, limits.edges)
    discovery = Collector("discovery", scope + "/entries")
    manifest = Collector("discovery", scope + "/pyproject.toml")
    collectors.extend(source.admission.collectors(scope=scope))
    collectors.extend((nodes, discovery, calls, manifest))
    coverage.extend(source.admission.evidence(rule, scope=scope))
    scripts, script_row = _scripts(source, manifest, rule)
    coverage.append(script_row)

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
    if expected > limits.edges:
        coverage.append(nodes.row(rule, observed=count, emitted=count))
        coverage.append(calls.exhausted(rule, observed=expected, emitted=0))
        coverage.append(discovery.unavailable(
            rule, "Call inventory exceeds graph budget", "Repeat within call budget",
        ))
        return graph
    dispatch = build_dispatch(source, inventory)
    for owner, record in _qualified(inventory, dispatch):
        if owner in graph.records:
            graph.ambiguous.add(owner)
        graph.records[owner] = None
    graph.uncertain_dispatch.update(dispatch.uncertain_owners)
    graph.uncertain_dispatch.update(owner for owner in graph.records if owner[0] in dispatch.uncertain_paths)
    graph.uncertain_dispatch.update(
        qualified for (owner, _), qualified in dispatch.qualified.items() if owner in dispatch.uncertain_owners
    )
    graph.raw.update((qualified, owner) for (owner, _), qualified in dispatch.qualified.items())
    coverage.append(nodes.row(
        rule, observed=count, emitted=count,
        reason="Ambiguous callable owners" if graph.ambiguous else None,
        recovery="Disambiguate declaration ownership" if graph.ambiguous else None,
    ))

    delegates = []
    total = expected
    synthetic = build_callable_owners(endpoint, inventory)
    unproven = {(path, cls["name"]) for path, data in inventory.items() if data["language"] == "python"
                for cls in data.get("classes", ())} - synthetic.keys()
    for caller, target, line, via in _delegates(synthetic, dispatch):
        total += 1
        if total <= limits.edges:
            delegates.append({
                "from": {"file": caller[0], "symbol": caller[1]},
                "to": {"file": target[0], "symbol": target[1]},
                "kind": "internal", "line": line, "via": via,
            })
    if total > limits.edges:
        coverage.append(calls.exhausted(rule, observed=total, emitted=0))
        coverage.append(discovery.unavailable(
            rule, "Call inventory exceeds graph budget", "Repeat within call budget",
        ))
        return graph

    snapshot = source.snapshot
    details = get_detailed_entry_points(
        inventory, root=snapshot.root, include_plugins=False, console_scripts=scripts,
    )
    row = discovery_evidence(rule, discovery, details, scope=discovery.source)
    graph.entries = tuple(
        FlowRoot((e["file"], e["symbol"]) if e["file"] else None, e["category"], e["id"])
        for e in entry_points_from_detailed_observations(details)
    )
    qualified = {owner for owner, _ in dispatch.qualified}
    if row["status"] == "complete" and any(
        e.owner not in graph.records or e.owner in qualified for e in graph.entries
    ):
        row.update(status="partial", reason="Missing entry owner", recovery="Resolve entry ownership")
    coverage.append(row)

    for owner, record in _qualified(inventory, dispatch):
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
    graph.calls = _sites(graph, [*rows, *delegates], dispatch, unproven)
    gaps = []
    if len(rows) < expected:
        gaps.append("Call observations omitted")
    uncertain = sum(site.uncertain for site in graph.calls)
    if uncertain:
        gaps.append(f"Unresolved or ambiguous call owners ({uncertain} occurrences)")
    # A replaced ordinary function may have no selected caller or entry.
    # Keep its own uncertainty without widening independent flow discovery.
    active = {site.target for site in graph.calls}
    active.update(entry.owner for entry in graph.entries)
    inactive = dispatch.replaced_functions - active
    dispatch_gaps = dispatch.uncertain_paths | {p for p, _ in dispatch.uncertain_owners - inactive}
    if dispatch_gaps:
        gaps.append(f"Unverified descriptor access or source ({len(dispatch_gaps)} paths)")
    gaps.extend(sorted(dispatch.limits))
    coverage.append(calls.row(
        rule, observed=total, emitted=len(graph.calls), reason=", ".join(gaps) or None,
        recovery="Resolve owners and repeat call collection" if gaps else None,
    ))
    graph.admitted = (source.admission.complete and not dispatch_gaps and len(rows) == expected
                      and row["status"] == script_row["status"] == "complete")
    return graph


def _lost_python_imports(graph: _Graph, peer: _Graph, sites: set[CallSite]):
    """Resolve the current occurrence's captured import against the opposite inventory.

    Only use that counterfactual to invalidate an external leaf. A renamed
    local expression can still call the same provider, while an unchanged
    spelling can refer to an entirely different package.
    """
    inventory = graph.source.inventory.inventory
    resolver = build_module_path_resolver(peer.source.inventory.inventory)
    wanted = {(graph.raw.get(s.caller, s.caller), s.line, s.expression) for s in sites}
    bound, lost = set(), set()
    for owner, record in _declarations(inventory):
        data = inventory.get(owner[0], {})
        if data.get("language") != "python":
            continue
        calls, bindings = record.get("calls", ()), record.get("call_bindings", ())
        if len(calls) != len(bindings):
            continue
        for index, (call, binding) in enumerate(zip(calls, bindings)):
            key = owner, call.get("line"), call.get("attr") or call["name"]
            if key not in wanted or binding.get("kind") != "import":
                continue
            context = PythonCallContext(record, index, resolver)
            decision = resolve_python_call_decision(call, owner[0], data, context)
            if decision.kind in {"internal", "external"}:
                bound.add(key)
            targets = {decision.file, *(item["file"] for item in decision.candidates)}
            if targets - {None} - graph.source.admission.paths.keys():
                lost.add(key)
    return bound, lost


def _check_providers(base: _Graph, head: _Graph, coverage: list[dict]) -> None:
    """A missing selected module can look like an external package to one resolver."""
    for scope, graph, peer in (("base", base, head), ("head", head, base)):
        if not peer.source.admission.paths.keys() - graph.source.admission.paths.keys():
            continue
        lost = {(peer.raw.get(site.caller, site.caller), site.expression) for site in peer.calls
                if site.kind == "internal" and site.target and site.expression
                and site.target[0] not in graph.source.admission.paths}
        unresolved = {site for site in graph.calls if site.kind != "internal"}
        if not unresolved:
            continue
        bound, lost_imports = _lost_python_imports(graph, peer, unresolved)
        missing: set[CallSite] = set()
        for site in unresolved:
            owner = graph.raw.get(site.caller, site.caller)
            key = owner, site.line, site.expression
            if key in lost_imports or key not in bound and (owner, site.expression) in lost:
                missing.add(site)
        graph.uncertain_providers.update(graph.raw.get(site.caller, site.caller) for site in missing)
        external = {site for site in missing if site.kind == "external"}
        if not external:
            continue
        graph.calls = tuple(replace(site, uncertain=True) if site in external else site
                            for site in graph.calls)
        row = next(item for item in coverage if item["source"] == scope + "/edges")
        gap = f"Lost selected providers ({len(external)} external occurrences)"
        row.update(status="partial", reason=", ".join(filter(None, (row["reason"], gap))),
                   recovery="Verify the removed or added providers and repeat call resolution")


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
    # A gap can invalidate an absence or an edge delta. Unequal records of
    # the same unique, independently admitted owner remain direct evidence.
    if graph.admitted and peer.admitted:
        precise = changed - graph.ambiguous - peer.ambiguous
    else:
        precise = {
            owner for owner in changed
            if graph.records[owner] is not None and peer.records.get(owner) is not None
            and graph.records[owner] != peer.records[owner]
            and all((path := side.source.admission.paths.get(owner[0])) is not None and path.complete
                    for side in (graph, peer))
        }
    reverse: dict[Owner, set[Owner]] = defaultdict(set)
    uncertain = graph.ambiguous | graph.uncertain_dispatch
    for site in graph.calls:
        if site.uncertain:
            uncertain.add(site.caller)
        elif site.kind == "internal" and site.target is not None:
            reverse[site.target].add(site.caller)
    affected = _walk(reverse, seeds - graph.ambiguous)
    unresolved = _walk(reverse, uncertain)

    def reaches(entry: FlowRoot, owners: frozenset[Owner]) -> bool:
        # A guard can call other functions alongside the displayed main.
        # Bind only its process projection, leaving other scripts independent.
        if entry.owner in owners:
            return True
        if entry.category != CATEGORY_PROCESS or entry.owner is None:
            return False
        path, symbol = entry.owner
        return (symbol == "main" and (path, "__main__") in owners
                and bool(graph.source.inventory.inventory.get(path, {}).get("main_block")))

    return EndpointImpact(
        frozenset(seeds), frozenset(seeds - precise), affected,
        tuple(e for e in graph.entries if reaches(e, affected)),
        tuple(e for e in graph.entries if e.owner not in graph.records or reaches(e, unresolved)),
        frozenset(graph.ambiguous), graph.calls,
    )


def discover_flow_impact(
    snapshots: DriftSnapshots, *, rule: str, limits: GraphLimits = GraphLimits(),
) -> FlowImpact:
    """Find callers at any static distance using each accepted graph independently."""
    collectors: list[Collector] = []
    coverage: list[dict] = []
    base = _capture(snapshots.base, "base", rule, limits, collectors, coverage)
    head = _capture(snapshots.head, "head", rule, limits, collectors, coverage)
    _check_providers(base, head, coverage)
    before, after = _impact(base, head), _impact(head, base)
    limitations = tuple(
        f"{scope} includes conservative candidates without confirmed callable changes"
        for scope, side in (("base", before), ("head", after)) if side.conservative
    )
    evidence = RuleFacts(rule, "1", tuple(collectors), tuple(coverage), limitations=limitations)
    return FlowImpact(before, after, evidence)

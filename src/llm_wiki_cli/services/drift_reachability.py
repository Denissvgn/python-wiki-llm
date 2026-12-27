"""Find candidate flow projections in two captured static call graphs.

Use inside open_drift_snapshots. A root is a candidate for inspection, never
a claim of runtime execution or a finding about the contents of a page.
"""

from __future__ import annotations

import ast
import tomllib
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from pathlib import PurePosixPath
from typing import TypeVar

from llm_wiki_engine.canonical_json import compact_bytes, sha256_digest
from llm_wiki_engine.knowledge_storage_io import read_guarded

from ..extractors.python_bindings import _definition_expressions, _scope_names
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
_Node = TypeVar("_Node")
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
    unverified: frozenset[Owner] = frozenset()
    uncertain_providers: set[Owner] = field(default_factory=set)
    entries: tuple[FlowRoot, ...] = ()
    roster: tuple[tuple[Collector, dict], ...] = ()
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


def _classes(inventory: dict) -> set[Owner]:
    """A call to a class does not show what its bases, decorators and metaclass run."""
    return {(path, cls["name"]) for path, data in inventory.items() for cls in data.get("classes", ())
            if data["language"] == "python" or cls.get("kind") == "class"}


def _sites(graph: _Graph, observations: list[dict]) -> tuple[CallSite, ...]:
    classes = _classes(graph.source.inventory.inventory)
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
            or target in classes
            or kind not in {"external", "internal"}
        )
        digest = sha256_digest(compact_bytes(edge))
        counts[digest] += 1
        sites.append(CallSite(caller, target, kind, edge["line"], digest, counts[digest],
                              uncertain, edge.get("name", "")))
    return tuple(sorted(sites, key=lambda site: (site.digest, site.occurrence)))


# Builtins that reach an attribute without spelling it as one. Those in _NAMED
# take its name as the second argument. The others can reach any attribute.
_NAMED = {"getattr", "hasattr", "setattr", "delattr"}
_WRITERS = {"setattr", "delattr", "vars"}
_REFLECTION = _NAMED | _WRITERS | {"attrgetter"}
_REBINDERS = {"globals", "exec", "eval"}  # can assign any name in a module
_FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)
_MAX_SOURCE_BYTES = 4 << 20
_MAX_TOTAL_BYTES = 128 << 20


@dataclass
class _Names:
    """Spellings in Python source, by owner. An empty symbol stands for module code."""

    reads: dict[Owner, set[str]] = field(default_factory=lambda: defaultdict(set))
    writes: dict[Owner, set[str]] = field(default_factory=lambda: defaultdict(set))
    uses: dict[Owner, set[tuple[str, str]]] = field(default_factory=lambda: defaultdict(set))
    renames: set[tuple[str, str]] = field(default_factory=set)  # new name, original
    makers: set[tuple[str, str]] = field(default_factory=set)  # name, decorator or call that made it
    hidden: set[Owner] = field(default_factory=set)


def _spelled(node: ast.AST | None) -> str:
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ""


def _collect_names(tree: ast.Module, path: str, owners: dict[int, Owner], names: _Names) -> None:
    """Attribute every spelling to its recorded callable, or to the closest one around it."""
    receivers = {
        method: args[0].arg
        for cls in tree.body if isinstance(cls, ast.ClassDef)
        for method in cls.body if isinstance(method, _FUNCTION) and not method.decorator_list
        and (args := method.args.posonlyargs + method.args.args)
        and args[0].arg not in _scope_names(method.body).bound
    }
    callees = set()
    pending: list[tuple[ast.AST, Owner, str | None]] = [(tree, (path, ""), None)]
    while pending:
        node, owner, receiver = pending.pop()
        children = ast.iter_child_nodes(node)
        if isinstance(node, (*_FUNCTION, ast.ClassDef)):
            header = _definition_expressions(node)
            # The call census skips a nested definition altogether. Its class
            # body, decorators and defaults still run as part of this owner.
            if owner[1] and (isinstance(node, ast.ClassDef) or node.decorator_list or any(
                isinstance(part, ast.Call) for value in header for part in ast.walk(value)
            )):
                names.hidden.add(owner)
            names.makers.update(
                (node.name, _spelled(item.func if isinstance(item, ast.Call) else item)) for item in node.decorator_list
            )
            if isinstance(node, _FUNCTION):
                pending.extend((value, owner, receiver) for value in header)
                owner, receiver, children = owners.get(node.lineno, owner), receivers.get(node), node.body
        elif isinstance(node, ast.alias):
            if node.asname:
                names.renames.add((node.asname, node.name.rpartition(".")[2]))
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                if isinstance(node.value, ast.Call):
                    names.makers.add((_spelled(target), _spelled(node.value.func)))
                elif isinstance(target, ast.Name) and not owner[1] and (original := _spelled(node.value)):
                    names.renames.add((target.id, original))
        elif isinstance(node, ast.Call):
            second = node.args[1] if len(node.args) > 1 else None
            member = second.value if isinstance(second, ast.Constant) and isinstance(second.value, str) else "*"
            names.uses[owner].add((_spelled(node.func), member))
            callees.add(node.func)
        elif isinstance(node, ast.Name):
            if node not in callees:
                names.uses[owner].add((node.id, "*"))
            if node.id in _REBINDERS:
                names.writes[owner].add("*")
        elif isinstance(node, ast.Attribute):
            names.reads[owner].add(node.attr)
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                instance = isinstance(node.value, ast.Name) and node.value.id == receiver
                names.writes[owner].add("." + node.attr if instance else node.attr)
        pending.extend((child, owner, receiver) for child in children)


def _reflect(names: _Names, aliases: dict[str, set[str]]) -> None:
    """Add what builtins reach by name, whatever the source calls those builtins."""
    reflection: dict[str, set[str]] = defaultdict(set)
    for builtin in _REFLECTION:
        for alias in _walk(aliases, {builtin}):
            reflection[alias].add(builtin)
    for owner, uses in names.uses.items():
        for name, member in uses:
            for builtin in reflection.get(name, ()):
                reached = member if builtin in _NAMED else "*"
                names.reads[owner].add(reached)
                if builtin in _WRITERS:
                    names.writes[owner].add(reached)
    for owner, reads in names.reads.items():
        if "__dict__" in reads:
            reads.add("*")
            names.writes[owner].add("*")


def _rebinding_names(symbol: str) -> set[str]:
    """Names whose assignment could replace a declaration. An instance can only replace a method."""
    cls, _, member = symbol.rpartition(".")
    return {"*", *symbol.split("."), "." + member if cls else symbol}


def unverified_owners(source: DriftSource) -> frozenset[Owner]:
    """Find Python callables whose captured calls may not show what runs.

    Nothing is proven here, so a matching name is enough. An attribute read may
    run any property of that name, whatever its receiver. An attribute write
    may replace any declaration of that name, also after a rename. Writing the
    name of a module may swap all that is imported through it, so it counts as
    much as a computed name or unverified source: no declaration is certain.
    An empty symbol covers the entire file.
    """
    snapshot = source.snapshot
    inventory = {path: data for path, data in source.inventory.inventory.items() if data["language"] == "python"}
    names = _Names()
    unverified: set[Owner] = set()
    remaining = _MAX_TOTAL_BYTES
    paths = snapshot.language_paths("python")
    for path in paths:
        try:
            content = read_guarded(snapshot.root / path, min(remaining, _MAX_SOURCE_BYTES)).content
            remaining -= len(content)
            if (source.inventory.source_snapshot is not snapshot
                    or sha256_digest(content) != snapshot.captured_content_hashes.get(path)):
                raise ValueError("Unbound or changed Python source")
            owners = {record.get("line", 0): owner for owner, record in _declarations({path: inventory.get(path, {})})}
            _collect_names(ast.parse(content), path, owners, names)
        except (OSError, ValueError, SyntaxError, RecursionError):
            unverified.add((path, ""))
            names.writes[path, ""].add("*")

    originals: dict[str, set[str]] = defaultdict(set)
    aliases: dict[str, set[str]] = defaultdict(set)
    for name, original in names.renames:
        originals[name].add(original)
        aliases[original].add(name)
    _reflect(names, aliases)
    properties = _walk(aliases, {name for name in aliases if "property" in name})
    accessors = {name for name, maker in names.makers if "property" in maker or maker in properties}
    if accessors:
        accessors.add("*")
    modules = {part for path in paths for part in PurePosixPath(path).with_suffix("").parts}
    declared = {owner: _rebinding_names(owner[1]) for owner, _ in _declarations(inventory)}
    rebindable = modules.union(originals, *declared.values())
    rebound = _walk(originals, set().union(*names.writes.values()))
    if rebound & modules:
        rebound |= {"*"}

    unverified |= names.hidden
    unverified.update(owner for owner, found in names.reads.items() if found & accessors)
    # Besides the declarations it replaces, a write qualifies the callable
    # that performs it. Every later call there can run something else.
    unverified.update(owner for owner, found in names.writes.items() if owner[1] and found & rebindable)
    unverified.update(owner for owner, found in declared.items() if found & rebound or (owner[0], "") in unverified)
    return frozenset(unverified)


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


def _entry_roster(
    source: DriftSource, scope: str, rule: str,
) -> tuple[tuple[FlowRoot, ...], tuple[tuple[Collector, dict], ...]]:
    """Enumerate entries from declarations alone, whatever the call graph costs."""
    manifest = Collector("discovery", scope + "/pyproject.toml")
    discovery = Collector("discovery", scope + "/entries")
    scripts, script_row = _scripts(source, manifest, rule)
    details = get_detailed_entry_points(
        source.inventory.inventory, root=source.snapshot.root, include_plugins=False, console_scripts=scripts,
    )
    entries = tuple(
        FlowRoot((e["file"], e["symbol"]) if e["file"] else None, e["category"], e["id"])
        for e in entry_points_from_detailed_observations(details)
    )
    row = discovery_evidence(rule, discovery, details, scope=discovery.source)
    return entries, ((manifest, script_row), (discovery, row))


def _capture(
    endpoint: DriftEndpoint, scope: str, rule: str, limits: GraphLimits,
    collectors: list[Collector], coverage: list[dict],
) -> _Graph:
    source = endpoint.accepted
    nodes = Collector("calls", scope + "/owners", limits.nodes, limits.nodes)
    calls = Collector("calls", scope + "/edges", limits.edges, limits.edges)
    graph = _Graph(source)
    graph.entries, graph.roster = _entry_roster(source, scope, rule)
    (manifest, script_row), (discovery, found) = graph.roster
    row = dict(found)  # The graph can qualify its own copy, never the roster.
    collectors.extend(source.admission.collectors(scope=scope, unread=True))
    collectors.extend((nodes, discovery, calls, manifest))
    coverage.extend(source.admission.evidence(rule, scope=scope, unread=True))
    coverage.extend((script_row, row))

    inventory = source.inventory.inventory
    # Count before resolving any calls. Do not select an arbitrary prefix of
    # an over-budget graph, which would make results depend on input order.
    expected = 0
    count = 0
    for owner, record in _declarations(inventory):
        count += 1
        if count > limits.nodes:
            coverage.append(nodes.exhausted(rule, emitted=0))
            coverage.append(calls.unavailable(
                rule, "Owner inventory exceeds graph budget", "Repeat within owner budget",
            ))
            return graph
        expected += len(record.get("calls", []))
    if expected > limits.edges:
        coverage.append(nodes.row(rule, observed=count, emitted=count))
        coverage.append(calls.exhausted(rule, observed=expected, emitted=0))
        return graph
    for owner, record in _declarations(inventory):
        if owner in graph.records:
            graph.ambiguous.add(owner)
        graph.records[owner] = None if owner in graph.ambiguous else sha256_digest(compact_bytes(record))
    graph.unverified = unverified_owners(source)
    coverage.append(nodes.row(
        rule, observed=count, emitted=count,
        reason="Ambiguous callable owners" if graph.ambiguous else None,
        recovery="Disambiguate declaration ownership" if graph.ambiguous else None,
    ))
    if row["status"] == "complete" and any(e.owner not in graph.records for e in graph.entries):
        row.update(status="partial", reason="Missing entry owner", recovery="Resolve entry ownership")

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
    uncertain = sum(site.uncertain for site in graph.calls)
    if uncertain:
        gaps.append(f"Unresolved or ambiguous call owners ({uncertain} occurrences)")
    if graph.unverified:
        paths = {path for path, _ in graph.unverified}
        gaps.append(f"Unverified descriptor access, replacement or source ({len(paths)} paths)")
    coverage.append(calls.row(
        rule, observed=expected, emitted=len(graph.calls), reason=", ".join(gaps) or None,
        recovery="Resolve owners and repeat call collection" if gaps else None,
    ))
    graph.admitted = (source.admission.readable and not graph.unverified and len(rows) == expected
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
    wanted = {(s.caller, s.line, s.expression) for s in sites}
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
        lost = {(site.caller, site.expression) for site in peer.calls
                if site.kind == "internal" and site.target and site.expression
                and site.target[0] not in graph.source.admission.paths}
        unresolved = {site for site in graph.calls if site.kind != "internal"}
        if not unresolved:
            continue
        bound, lost_imports = _lost_python_imports(graph, peer, unresolved)
        missing: set[CallSite] = set()
        for site in unresolved:
            key = site.caller, site.line, site.expression
            if key in lost_imports or key not in bound and (site.caller, site.expression) in lost:
                missing.add(site)
        graph.uncertain_providers.update(site.caller for site in missing)
        external = {site for site in missing if site.kind == "external"}
        if not external:
            continue
        graph.calls = tuple(replace(site, uncertain=True) if site in external else site
                            for site in graph.calls)
        row = next(item for item in coverage if item["source"] == scope + "/edges")
        gap = f"Lost selected providers ({len(external)} external occurrences)"
        row.update(status="partial", reason=", ".join(filter(None, (row["reason"], gap))),
                   recovery="Verify the removed or added providers and repeat call resolution")


def _walk(edges: dict[_Node, set[_Node]], seeds: set[_Node]) -> frozenset[_Node]:
    seen = set(seeds)
    pending = list(seeds)
    while pending:
        for node in edges.get(pending.pop(), ()):
            if node not in seen:
                seen.add(node)
                pending.append(node)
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
    uncertain = graph.ambiguous | graph.unverified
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

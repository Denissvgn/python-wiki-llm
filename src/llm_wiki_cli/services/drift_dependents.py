"""Section candidates from the two accepted source graphs, before rendering."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from llm_wiki_engine.knowledge_storage import KnowledgeStorageError, digest
from llm_wiki_engine.knowledge_storage_io import read_guarded

from . import drift_reachability as reach
from .change_selection import _safe_diff_path
from .drift_dependencies import _lexical_imports, _MAX_INPUT_BYTES
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_reachability import FlowRoot, GraphLimits
from .drift_snapshots import DriftSnapshots, DriftSource
from .imports import build_module_path_resolver
from .python_stdlib import python_stdlib_module_names
from .relationships import _build_class_index, _resolved_bases

_Edge = tuple[str, str]  # provider path, consumer path
_Inheritance = tuple[reach.Owner, reach.Owner]  # base, subclass
_SCRIPT = {"javascript", "typescript"}


@dataclass(frozen=True)
class EndpointDependents:
    paths: frozenset[str]
    flows: tuple[FlowRoot, ...]
    entries: tuple[FlowRoot, ...]  # full naming roster, including unaffected roots


@dataclass(frozen=True)
class Dependents:
    base: EndpointDependents
    head: EndpointDependents
    evidence: RuleFacts


def _python_gap(source: DriftSource, path: str, data: dict) -> str | None:
    """Verify static capture against the same committed bytes as the boundary rule."""
    try:
        content = read_guarded(source.snapshot.root / path, _MAX_INPUT_BYTES).content
        if digest(content) != source.snapshot.captured_content_hashes[path]:
            return "Import source identity changed"
        counts, _, dynamic = _lexical_imports(content)
        if dynamic:
            return "Runtime imports"
        captured = Counter((item["module"], item["name"], item["type"])
                           for item in data.get("imports", ()))
        if counts != captured:
            return "Incomplete import observations"
    except (KnowledgeStorageError, KeyError, TypeError, ValueError, SyntaxError, RecursionError):
        return "Unverified Python imports"
    return None


def _links(
    source: DriftSource, request: Collector, rule: str, limit: int,
) -> tuple[set[_Edge], dict]:
    """Retain possible providers as candidates without certifying ambiguous bindings."""
    inventory = source.inventory.inventory
    resolver = build_module_path_resolver(
        inventory, project_root=source.snapshot.root, source_snapshot=source.snapshot,
    )
    edges: set[_Edge] = set()
    gaps = set()
    unknown = False
    work = 0
    for path in sorted(inventory):
        data = inventory[path]
        language = data["language"]
        if language == "python" and (gap := _python_gap(source, path, data)):
            gaps.add(gap)
            unknown = True
        if data.get("import_gaps"):
            gaps.add("Incomplete import observations")
            unknown = True
        for record in data.get("imports", ()):
            module = record.get("module") or ""
            name = record.get("name") or ""
            kind = record.get("type")
            targets = resolver.import_candidates(module, name, path, import_type=kind)
            # from package import child can depend on both the child and
            # bindings in the package initializer, including re-exports.
            parents = resolver.candidates(module, path) if kind == "from" else set()
            if (len(targets) > 1 and language != "go") or len(parents) > 1:
                gaps.add("Ambiguous import providers")
            if record.get("resolution") == "unresolved" or (
                not targets and not (
                    language == "python" and module.split(".", 1)[0] in python_stdlib_module_names()
                )
            ):
                gaps.add("Unresolved imports")
            providers = targets | parents
            cost = max(1, len(providers))
            if work + cost > limit:
                return edges, request.exhausted(rule, emitted=work)
            work += cost
            edges.update((target, path) for target in providers if target != path)

        # Go methods retain the declaration file after attachment to a
        # type in another file. Either side can change the other's page.
        if language == "go":
            if any(fn.get("receiver") for fn in data.get("functions", ())):
                gaps.add("Unattached Go receiver")
            for cls in data.get("classes", ()):
                for method in cls.get("methods", ()):
                    declaration = method.get("source_file", path)
                    if declaration != path:
                        if work + 1 > limit:
                            return edges, request.exhausted(rule, emitted=work)
                        work += 1
                        if declaration not in inventory:
                            gaps.add("Unknown method declaration")
                        else:
                            edges.update(((declaration, path), (path, declaration)))
    return edges, request.row(
        rule, observed=None if unknown else work, emitted=work, reason=", ".join(sorted(gaps)) or None,
        recovery="Resolve import and receiver ownership and repeat discovery" if gaps else None,
    )


def _closure(reverse: dict[str, set[str]], seeds: set[str]) -> frozenset[str]:
    seen = set(seeds)
    pending = list(seeds)
    while pending:
        for path in reverse.get(pending.pop(), ()):
            if path not in seen:
                seen.add(path)
                pending.append(path)
    return frozenset(seen)


def _inheritance(
    inventory: dict, request: Collector, rule: str, limit: int,
) -> tuple[set[_Inheritance], dict]:
    """Resolve the generator's structure rows before its per-entity display limit."""
    count = sum(len(cls.get("bases") or ()) for data in inventory.values()
                for cls in data.get("classes", ()))
    if count > limit:
        return set(), request.exhausted(rule, observed=count, emitted=0)
    links: set[_Inheritance] = set()
    if count:
        # A Go embed or a qualified base may resolve without a direct import.
        # An unlinked base still renders on its own class, with no reciprocal
        # subclass row. Never guess its owner by independently matching names.
        bases = _resolved_bases(inventory, *_build_class_index(inventory), relation_limit=None)
        for child, records in bases.items():
            for record in records:
                if record["file"] and record["file"] != child[0]:
                    links.add(((record["file"], record["name"]), child))
    return links, request.row(rule, observed=count, emitted=count)


def _endpoint(
    graph: reach._Graph, impact: reach.EndpointImpact, edges: set[_Edge],
    seeds: set[str], extra: set[str], inbound: set[str], full: bool,
) -> EndpointDependents:
    selected = graph.source.admission.paths.keys()
    if full:
        return EndpointDependents(frozenset(selected), graph.entries, graph.entries)

    reverse: dict[str, set[str]] = defaultdict(set)
    for provider, consumer in edges:
        reverse[provider].add(consumer)
    paths = _closure(reverse, seeds & selected) | (inbound & selected)
    # File-level owner moves have no changed declaration in the call graph.
    # Widen those explicitly; normal edits retain qualified root precision.
    additional = _closure(reverse, extra & selected) if extra else ()
    roots = set(impact.roots) | set(impact.uncertain_roots)
    flows = tuple(entry for entry in graph.entries if entry in roots or (
        entry.owner and entry.owner[0] in additional
    ))
    return EndpointDependents(paths, flows, graph.entries)


def discover_dependents(
    snapshots: DriftSnapshots, *, seeds: Iterable[str] = (),
    rule: str = "section-dependents", limits: GraphLimits = GraphLimits(),
) -> Dependents:
    """Map source-relative owner paths plus content changes inside open_drift_snapshots.

    Use the call collector's complete pre-display roster once per endpoint.
    Import/receiver bindings and declared bases each have a separate work
    allowance of limits.edges per endpoint, counting misses as well.
    """
    if isinstance(seeds, (str, bytes, Mapping)):
        raise ValueError("Expected a collection of source paths")
    extra = {_safe_diff_path(path) for path in seeds}
    base, head = snapshots.base.accepted, snapshots.head.accepted
    before, after = base.snapshot.captured_content_hashes, head.snapshot.captured_content_hashes
    changed = {path for path in before.keys() | after.keys() if before.get(path) != after.get(path)}
    selected = base.admission.paths.keys() | head.admission.paths.keys()
    full = bool(
        snapshots.base.changed_controls or snapshots.head.changed_controls
        or (changed | extra) - selected
        or any(source.snapshot.captured_input_kinds.get(path, ("source",)) != ("source",)
               for source in (base, head) for path in changed)
    )
    limitations: list[str] = []
    if full:
        limitations.append("Global input or selection change expanded discovery to all selected paths")

    collectors: list[Collector] = []
    coverage: list[dict] = []

    def capture(source: DriftSource, scope: str) -> tuple[reach._Graph, set[_Edge], set[_Inheritance]]:
        graph = reach._capture(source, scope, rule, limits, collectors, coverage)
        request = Collector("dependency-resolution", scope + "/bindings", limits.edges, limits.edges)
        collectors.append(request)
        edges, row = _links(source, request, rule, limits.edges)
        coverage.append(row)
        edges.update(
            (site.target[0], site.caller[0]) for site in graph.calls
            if site.target is not None and site.kind == "internal"
        )
        bases = Collector("dependency-resolution", scope + "/bases", limits.edges, limits.edges)
        collectors.append(bases)
        links, row = _inheritance(source.inventory.inventory, bases, rule, limits.edges)
        coverage.append(row)
        return graph, edges, links

    old, old_edges, old_bases = capture(base, "base")
    new, new_edges, new_bases = capture(head, "head")
    old_impact, new_impact = reach._impact(old, new), reach._impact(new, old)
    # If resolution changed under an unchanged importer, inspect its
    # consumers on both sides, even after the former provider disappeared.
    affected = changed | extra | {consumer for _, consumer in old_edges ^ new_edges}
    # Compare class identities before merging file edges. An existing import
    # or a second base in the same file can otherwise mask a lost binding.
    affected.update(child[0] for _, child in old_bases ^ new_bases)
    for edges, links in ((old_edges, old_bases), (new_edges, new_bases)):
        edges.update((parent[0], child[0]) for parent, child in links)
    for scope, impact in (("base", old_impact), ("head", new_impact)):
        affected.update(path for path, _ in impact.seeds)
        if impact.conservative:
            limitations.append(f"{scope} includes candidates without confirmed callable changes")
    if any(row["status"] != "complete" for row in coverage):
        full = True
        limitations.append("Incomplete graph evidence expanded discovery to all selected paths")

    # The helper does not preserve export-from edges or the original Rust
    # impl path. Expand the affected language instead of guessing ownership.
    for family in (_SCRIPT, {"rust"}):
        paths = {path for source in (base, head)
                 for path, outcome in source.admission.paths.items() if outcome.language in family}
        if paths & affected:
            extra.update(paths)
            limitations.append(f"Expanded {'/'.join(sorted(family))} discovery to all selected files")

    # A provider's own inbound table or entity references can change even
    # when only the importer changed. Its other clients remain independent.
    inbound = {provider for edges in (old_edges, new_edges)
               for provider, consumer in edges if consumer in affected}
    args = affected | extra, extra - changed, inbound, full
    left = _endpoint(old, old_impact, old_edges, *args)
    right = _endpoint(new, new_impact, new_edges, *args)
    return Dependents(left, right, RuleFacts(
        rule, "1", tuple(collectors), tuple(coverage), limitations=tuple(limitations),
    ))

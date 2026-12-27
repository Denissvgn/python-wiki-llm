"""Reproduce code-docs global and graph views inside open_drift_snapshots.

Only the accepted profile can enable optional pages. Discovery selects which
bodies need comparison, never the live roster used for links and retirements.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from pathlib import Path
import re
from types import MappingProxyType

from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_storage import MAX_OBJECT_BYTES
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.markdown_sections import normalize_markdown
from llm_wiki_engine.paths import is_test_source_path
from llm_wiki_engine.source_retirement import discover_retired_entities
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.sync_manifest import SyncManifest
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, mcp_uri

from . import bootstrap_runtime as generator
from .domain_pack import CODE_DOCS_PACK, using_pack
from .drift_admission import named_paths
from .drift_evidence import Collector, discovery_evidence
from .drift_facts import RuleFacts
from .drift_lookups import LookupLimits
from .drift_mapping import EndpointMapping
from .drift_owners import _generator_inventory
from .drift_reachability import Owner, _declarations, _scripts
from .drift_sections import _wiki_root
from .drift_snapshots import DriftEndpoint
from .drift_traversal import FlowVerification, TraversalBudgetError, build_flow_verifier
from .drift_views import ViewPage, _workflows
from .entrypoints import build_flow_context
from .extraction_service import AmbiguousWorkflowOwner, _allocated_workflows
from .infrastructure_sync import (
    InfrastructureSyncPlan, infrastructure_page_names, infrastructure_tombstone_markdown,
)
from .sync_transitions import source_page_custody
from .workflow_migration import has_generated_surface_shape

_ARCHITECTURE = {PageKind.DEPENDENCIES: "Dependencies", PageKind.LOAD_ORDER: "Load order"}
_FLOW_STAGES = (
    ("flow-traversal", "traversal", "Calls or dispatch that static analysis cannot resolve"),
    ("flow-effects", "scoped", "Callables without verified effects in the captured trace"),
    ("flow-reachable-effects", "reachable", "Callables or dispatch without verified effects in the full closure"),
)
_ENTRY_POINT = re.compile(r"(?m)^\*\*Entry point:\*\* `([^`\r\n]+)`")  # As in sync_runtime.
_INPUT_ERRORS = (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, RecursionError, OverflowError)
_NO_FLOW_EVIDENCE = "Flow evidence unavailable"


@dataclass(frozen=True)
class ViewProjection:
    pages: Mapping[str, str]
    evidence: RuleFacts
    excluded_headings: frozenset[str]
    active: frozenset[str] | None  # None cannot prove a retirement.
    infrastructure: tuple[ViewPage, ...] = ()
    departed: tuple[ViewPage, ...] = ()  # Infrastructure pages that a sync no longer keeps.
    enumerated: frozenset[PageKind] = frozenset()
    occupied: frozenset[str] = frozenset()
    index_omissions: Mapping[str, frozenset[str]] = field(default_factory=dict)
    flow_verification: Mapping[str, FlowVerification] = field(default_factory=dict)
    analysis: tuple[RuleFacts, ...] = ()
    standing: frozenset[str] = frozenset()  # Pages that a sync lists, but does not write.

    def proves_absent(self, kind: PageKind, path: str) -> bool:
        """A missing projection alone cannot prove a destination was retired."""
        return kind in self.enumerated and portable_path_key(path) not in self.occupied


def _index_retirements(
    manifest: SyncManifest | None, wiki: Path | None, inventory: dict, maps: generator._BootstrapPageMaps,
    source_content_hashes: Mapping[str, str],
) -> list[str]:
    """Return the retired pages that the index lists after a sync of this recorded state."""
    if manifest is None:
        return []
    if wiki is None:
        if discover_retired_entities(manifest, inventory):
            raise ValueError("Missing prior entity custody")
        return []
    return [page.final_path for page in source_page_custody(
        wiki, manifest, inventory, module_page_map=maps.module_page_map,
        entity_occurrence_page_map=maps.entity_occurrence_page_name_cache, source_content_hashes=source_content_hashes,
    ).retained if page.retired]


def _view_contracts(endpoint: DriftEndpoint, inventory: dict, manifest: SyncManifest | None) -> dict:
    snapshot = endpoint.accepted.snapshot
    spec = None
    if endpoint.specs:
        # A code-docs generation has one source-relative export. The drift
        # capture can admit a wider repository-relative set for other rules.
        (path, outcome), = endpoint.specs.items()
        if outcome.state != "admitted":
            raise ValueError("Unavailable OpenAPI export")
        spec = (endpoint.root / path).relative_to(endpoint.proposed.snapshot.root).as_posix()
    if manifest and "openapi" in manifest.generation_inputs:
        prior = manifest.generation_inputs["openapi"]
        if not isinstance(prior, Mapping) or not spec or prior.get("path") != spec:
            raise ValueError("Accepted export did not match capture")
    return generator.build_api_contracts(
        inventory, openapi_file=snapshot.root / spec if spec else None,
        source_root=snapshot.root, source_snapshot=snapshot,
    )


def _view_entries(
    endpoint: DriftEndpoint, inventory: dict, contracts: dict, policy: dict, wiki: Path | None,
    *, uncertain: set[str],
) -> tuple[list[dict], dict[str, dict]]:
    snapshot = endpoint.accepted.snapshot
    scripts = generator.read_console_scripts(str(snapshot.root), source_snapshot=snapshot)
    declared, evidence = _scripts(endpoint.accepted, Collector("discovery", endpoint.sha), "views")
    if evidence["status"] != "complete" or scripts != declared:
        raise ValueError("Generator cannot reconcile selected console scripts")
    details = generator.get_detailed_entry_points(
        inventory, root=snapshot.root, console_scripts=scripts, include_plugins=False,
    )
    request = Collector("discovery", endpoint.sha)
    if discovery_evidence("views", request, details, scope=endpoint.sha)["status"] != "complete":
        raise ValueError("Incomplete entry points")
    detected = generator.attach_routes_to_entry_points(
        generator.entry_points_from_detailed_observations(details, include_provenance=True), contracts,
    )
    selected = {}
    seen: dict[str, str] = {}
    categories = policy.get("categories")
    if categories is not None and (
        not isinstance(categories, list) or not all(isinstance(c, str) and c for c in categories)
    ):
        raise ValueError("Invalid accepted flow categories")
    for entry in detected:
        path = canonical_path(PageKind.FLOWS, entry["id"])
        key = portable_path_key(path)
        if key in seen:
            uncertain.add(key)
            selected.pop(seen[key], None)
            continue
        seen[key] = path
        # Existing pages survive a narrower creation policy. The candidate
        # tree cannot exempt or add an entry by changing its own wiki.
        if (wiki is not None and (wiki / path).is_file()) or (
            policy.get("enabled", True)
            and (categories is None or entry["category"] in categories)
            and not (policy.get("exclude_tests") and entry["file"] and is_test_source_path(entry["file"]))
        ):
            selected[path] = entry
    return detected, selected


def _view_workflows(
    inventory: dict, *, uncertain: set[str] | None = None,
) -> tuple[dict[str, dict], set[str]]:
    # Check every allocated occurrence, including repeated identical owners.
    if uncertain is None:
        uncertain = set()
    groups: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    names: set[str] = set()
    gaps: set[str] = set()
    for name, source, symbol, _ in _workflows(inventory):
        names.add(name)
        try:
            path = canonical_path(PageKind.WORKFLOWS, name)
        except ValueError:
            gaps.add("Invalid workflow destination")
            continue
        groups[portable_path_key(path)].append((path, source, symbol))

    try:
        graph = generator.get_call_graph(inventory)
    except AmbiguousWorkflowOwner:
        graph = {
            name: row for name, _, _, row in _allocated_workflows(inventory)
            if len(groups[portable_path_key(canonical_path(PageKind.WORKFLOWS, name))]) == 1
        }
    if graph.keys() - names:
        gaps.add("Unexpected generated workflow entries")
        for extra in graph.keys() - names:
            uncertain.add(portable_path_key(canonical_path(PageKind.WORKFLOWS, extra)))
    verified = {}
    for key, owners in groups.items():
        if len(owners) != 1:
            gaps.add(f"Colliding workflow owners at {key}")
            uncertain.add(key)
            continue
        (path, source, symbol), = owners
        row = graph.get(Path(path).stem)
        module = Path(source).stem
        if (not isinstance(row, dict) or row.get("entry_module_path") != source
                or row.get("entry_module") != module or row.get("entry") != f"{module}.{symbol}"):
            gaps.add(f"Unverified workflow owner at {path}")
            uncertain.add(key)
            continue
        verified[path] = row
    return verified, gaps


def _standing_pages(
    endpoint: DriftEndpoint, wiki_dir: str, former: Path | None, kind: PageKind,
    managed: Mapping[str, str] | None, live: Mapping[str, str | None], limits: LookupLimits,
) -> dict[str, str]:
    """Read the flow or workflow pages that a sync lists, but never writes again.

    It leaves an existing page alone if no record names its source or if the
    page does not look generated, because somebody may have written it. A
    change cannot exempt a page that way. The accepted wiki decides about each
    page that it has, and a new entry with a source needs a generated one.
    """
    wiki = _wiki_root(endpoint, wiki_dir)
    directory = locate_exact_repository_path(wiki, kind.value)
    if managed is None or directory is None:
        return {}
    present = {canonical_path(kind, p.stem) for p in directory.iterdir() if p.suffix == ".md" and p.is_file()}
    accepted = {path for path in present if (former / path).is_file()} if former else set()
    recorded = _read_pages(former, sorted(accepted & managed.keys()), limits) if former else {}
    authored = {path for path, text in recorded.items() if not has_generated_surface_shape(kind, text)}
    standing = _read_pages(wiki, sorted(
        path for path in present if path in authored
        or path not in managed and (path in accepted or not live.get(path))
    ), limits)
    # The change can also have such a page generated again.
    return {path: text for path, text in standing.items()
            if path not in authored or not has_generated_surface_shape(kind, text)}


def _standing_entry(text: str) -> str:
    match = _ENTRY_POINT.search(text)
    return match[1] if match else ""


def _view_architecture(
    endpoint: DriftEndpoint, inventory: dict, modules: dict, policy: dict, wiki: Path | None,
    enabled: frozenset[PageKind], detail: str,
) -> dict[PageKind, str]:
    if detail not in ("auto", "package", "module"):
        raise ValueError("Unsupported dependency graph detail")
    if policy.get("enabled") and policy.get("exclude_tests"):
        inventory = {p: d for p, d in inventory.items() if not is_test_source_path(p)}
    snapshot = endpoint.accepted.snapshot
    analysis = generator.analyze_dependencies(inventory, str(snapshot.root), source_snapshot=snapshot)
    result = {}
    for kind in _ARCHITECTURE:
        if kind not in enabled:
            continue
        if not analysis["graph"]["nodes"] and not (wiki and (wiki / canonical_path(kind)).is_file()):
            continue
        result[kind] = (
            generator._generate_dependencies_md(analysis, modules, detail=detail, diagram_style={})
            if kind is PageKind.DEPENDENCIES else generator._generate_load_order_md(analysis, modules)
        )
    return result


def _view_flow_pages(
    endpoint: DriftEndpoint, inventory: dict, modules: dict, flows: dict[str, dict],
    selected: Mapping[str, ViewPage], contracts: dict | None, data_flow: bool,
    uncertain_providers: frozenset[Owner],
):
    """Share one graph across the affected entries without limiting the input roster."""
    edges = generator.resolve_call_edges(inventory)
    if len(edges) != sum(len(record.get("calls", [])) for _, record in _declarations(inventory)):
        raise ValueError("Incomplete call edges")
    calls = build_flow_context(edges)
    context = generator.build_data_flow_context(
        inventory, edges, data_effect_observations=endpoint.accepted.inventory.data_effect_observations,
    ) if data_flow else None
    # The renderer consumes the original inventory and display profile. A
    # failed evidence capture must never discard an independently rendered page.
    failure = ""
    try:
        verifier = build_flow_verifier(
            endpoint, inventory, edges, uncertain_providers=uncertain_providers,
        )
    except TraversalBudgetError as exc:
        verifier = None
        failure = str(exc)
    except _INPUT_ERRORS:
        verifier = None
        failure = _NO_FLOW_EVIDENCE
    for path in sorted(selected):
        try:
            entry = flows[path]
            page = selected[path]
            owner = (entry["file"], entry["symbol"]) if entry["file"] else (None, None)
            if (*owner, entry["category"]) != (page.source, page.symbol, page.category):
                raise ValueError("Flow owner changed")
            flow = generator.build_flow(entry, edges, context=calls)
            summary = generator.analyze_data_flow(inventory, flow, edges, context=context) if data_flow else None
            text = generator._generate_flow_md(
                flow, modules, data_flow=summary, diagram_style={},
                api_contract_operations=generator._api_operations_for_entry_point(contracts, entry),
            )
        except _INPUT_ERRORS:
            yield path, None, None, failure
            continue
        try:
            proof = verifier.inspect(flow) if verifier is not None else None
        except _INPUT_ERRORS:
            proof = None
        yield path, text, proof, failure


def _flow_analysis(
    scope: str, roster: Collection[str], proofs: Mapping[str, FlowVerification], failure: str, data_flow: bool,
) -> RuleFacts:
    """Count the flows that static analysis could follow to the end.

    A flow page states its own cutoffs, unresolved calls and omitted effects,
    and comparing the page covers that text. This evidence describes what lies
    beyond it. It can qualify a review, but neither confirm nor clear a page.
    The reasons for each flow stay in its verification record.
    """
    rule = "flow-closure-" + scope
    recovery = "Confirm the runtime behavior of affected flows in their source"
    requests, rows = [], []
    for origin, stage, reason in _FLOW_STAGES if data_flow else _FLOW_STAGES[:1]:
        request = Collector(origin, scope)
        requests.append(request)
        if failure:
            rows.append(request.unavailable(rule, failure, recovery))
            continue
        followed = sum(path in proofs and not getattr(proofs[path], stage).reason for path in roster)
        gap = followed < len(roster)
        rows.append(request.row(
            rule, observed=len(roster), emitted=followed,
            reason=reason if gap else None, recovery=recovery if gap else None,
        ))
    return RuleFacts(rule, "1", tuple(requests), tuple(rows))


def _read_pages(wiki: Path, paths: list[str], limits: LookupLimits) -> dict[str, str]:
    """Read committed pages twice within one budget. An edit in between is an error."""
    session = StorageReadSession(wiki, max_bytes=limits.bytes)
    texts = {}
    with session.phase():
        for path in paths:
            remaining = min(limits.expanded_bytes, limits.bytes // 2) - session.bytes_read
            texts[path] = decode_markdown_bytes(session.read(path, min(MAX_OBJECT_BYTES, remaining)))
    session.recheck()
    return texts


def _markdown_title(text: str) -> str:
    """Match sync_runtime._markdown_title without an unguarded second read."""
    return next((line.strip().lstrip("#").strip() for line in text.splitlines()
                 if line.strip().startswith("#")), "")


def _preamble(text: str) -> str:
    return normalize_markdown(text).partition("\n## ")[0].rstrip()


def _view_guide_entries(endpoint: DriftEndpoint, wiki_dir: str, limits: LookupLimits) -> list[dict]:
    """Only authored guide titles and names feed sync's generated guide list."""
    wiki = _wiki_root(endpoint, wiki_dir)
    directory = locate_exact_repository_path(wiki, PageKind.GUIDES.value)
    if directory is None:
        return []
    files = sorted(path for path in directory.iterdir() if path.name.endswith(".md"))
    if len(files) > min(limits.pages, limits.records):
        raise ValueError("Guide page budget exhausted")
    relatives = [canonical_path(PageKind.GUIDES, path.stem) for path in files]
    if any(path != wiki / relative for path, relative in zip(files, relatives)):
        raise ValueError("Noncanonical guide")
    texts = _read_pages(wiki, relatives, limits)
    return [{"name": Path(relative).stem, "label": _markdown_title(text)} for relative, text in texts.items()]


def _infrastructure_inventory(endpoint: DriftEndpoint) -> dict:
    snapshot = endpoint.accepted.snapshot
    inventory = generator.get_docker_inventory(snapshot.root, source_snapshot=snapshot)
    if any(item.rel_path not in inventory for item in (*snapshot.dockerfile_candidates, *snapshot.compose_candidates)):
        raise ValueError("Missing selected Docker or Compose observations")
    for path, info in generator.get_yaml_infrastructure_inventory(snapshot.root, source_snapshot=snapshot).items():
        inventory.setdefault(path, info)
    return inventory


@dataclass(frozen=True)
class _InfrastructureView:
    entries: list[dict]
    owners: tuple[ViewPage, ...]
    pages: dict[str, str]
    departed: tuple[ViewPage, ...]  # Pages that a sync deletes or has deleted.
    standing: frozenset[str] = frozenset()  # Pages that somebody else keeps in this directory.


def _infrastructure_page(path: str, source: str) -> ViewPage:
    kind = PageKind.INFRASTRUCTURE
    name = Path(path).stem
    if path != canonical_path(kind, name):
        raise ValueError("Noncanonical infrastructure destination")
    return ViewPage(path, kind, mcp_uri(kind, name), (), source=source)


def _infrastructure_history(plan: InfrastructureSyncPlan) -> dict[str, dict[str, object]]:
    """Return every source that the previous state knew and this commit no longer has."""
    records = plan.next_state["tombstones"]
    if not isinstance(records, dict):
        raise ValueError("Invalid infrastructure history")
    return records


def _removal_notice(page: str, text: str, inventory: Mapping[str, dict]) -> tuple[str, str] | None:
    """Recognize the page that a sync keeps for a removed file, whatever state recorded it."""
    fields = dict(re.findall(r"^\*\*(Path|Type):\*\* `([^`\n]+)`$", _preamble(text), re.M))
    if len(fields) != 2 or fields["Path"] in inventory or page not in infrastructure_page_names(fields["Path"]):
        return None
    notice = infrastructure_tombstone_markdown(fields["Path"], {"adapter": fields["Type"]})
    return (fields["Path"], notice) if _preamble(text) == _preamble(notice) else None


def _view_infrastructure_entries(
    endpoint: DriftEndpoint, wiki_dir: str, manifest: SyncManifest | None, own: SyncManifest | None,
    required: bool, modules: dict[str, str], limits: LookupLimits,
) -> _InfrastructureView:
    """Project every infrastructure page that a sync of this commit writes, keeps or deletes.

    Names and contents follow from the sources. The accepted manifest and the
    commit's own one supply the history. The latter covers several syncs on one
    branch. It can move an obligation to another page, but not drop it.
    """
    wiki = _wiki_root(endpoint, wiki_dir)
    directory = locate_exact_repository_path(wiki, PageKind.INFRASTRUCTURE.value)
    existing = {p.relative_to(wiki).as_posix() for p in directory.iterdir()
                if p.suffix == ".md" and p.is_file()} if directory else set()
    snapshot = endpoint.accepted.snapshot
    inventory = _infrastructure_inventory(endpoint)
    plan, latest = (
        generator.build_infrastructure_sync_plan(
            snapshot, inventory, generation_inputs=state.generation_inputs if state else None,
        ) for state in (manifest, own or manifest)
    )
    accepted, recent = _infrastructure_history(plan), _infrastructure_history(latest)
    if not inventory and not existing and not accepted and not recent and not required:
        return _InfrastructureView([], (), {}, ())
    if manifest is None:
        raise ValueError("Missing infrastructure custody")

    current = {str(plan.current_sources[path]["page_path"]): path for path in inventory}
    known = {
        str(row["page_path"]): path for history in (accepted, recent) for path, row in history.items()
    } | {str(row["page_path"]): path for state in (plan, latest) for path, row in state.prior_sources.items()}
    # The page of a source can change its name in between. Follow the latest
    # record if its name fits the source and a move names an existing target.
    history = accepted | {
        path: row for path, row in recent.items() if row["page_path"] in infrastructure_page_names(path)
        and (row["reason"] == "source-removed" or row.get("moved_to") in inventory.keys() | recent.keys())
    }
    notices = [(str(row["page_path"]), path, infrastructure_tombstone_markdown(path, row))
               for path, row in history.items() if row["reason"] == "source-removed"]
    removed = {page: (path, notice) for page, path, notice in notices}
    if (len({portable_path_key(page) for page in (*current, *removed)}) != len(current) + len(notices)
            or len(current) + len(removed) + len(existing) > min(limits.pages, limits.records)):
        raise ValueError("Ambiguous or over-budget infrastructure destinations")
    others = existing - current.keys() - removed.keys()
    texts = _read_pages(wiki, sorted(others), limits)
    # A notice stays current for as long as its file is absent. The records
    # decide about a page that they know, for example after a move.
    removed.update((page, notice) for page, text in texts.items()
                   if page not in known and (notice := _removal_notice(page, text, inventory)))
    departed = dict(known, **dict.fromkeys(plan.deselected_page_paths, "."))
    departed = {page: path for page, path in departed.items() if page not in current and page not in removed}

    unsupported = generator.unsupported_source_summary(
        snapshot, supported_languages=endpoint.accepted.inventory.statuses,
    )
    pages = {page: generator._generate_infrastructure_md(path, inventory[path], modules, unsupported)
             for page, path in current.items()}
    pages.update((page, notice) for page, (_, notice) in removed.items())
    entries = [{"name": Path(page).stem, "type": inventory[path]["type"],
                "label": generator.infrastructure_display_label(path, inventory[path])}
               for page, path in current.items()]
    # A sync lists every other page in this directory by its title.
    standing = others - departed.keys() - removed.keys()
    entries.extend({"name": Path(page).stem, "label": _markdown_title(pages.get(page) or texts[page])}
                   for page in sorted(standing | removed.keys()))
    owners = {**{page: path for page, (path, _) in removed.items()}, **current}
    return _InfrastructureView(
        entries, tuple(_infrastructure_page(page, path) for page, path in sorted(owners.items())), pages,
        tuple(_infrastructure_page(page, path) for page, path in sorted(departed.items())), frozenset(standing),
    )


def _view_index(
    inventory: dict, maps: generator._BootstrapPageMaps, retired: list[str], workflows: dict,
    flows: dict, architecture: list[dict], api: bool, guides: list[dict], infrastructure: list[dict],
    *, standing: Mapping[str, str], log_present: bool,
) -> str:
    others = {path: _standing_entry(text) for path, text in standing.items() if path not in flows and path not in workflows}
    return generator._generate_index_md(
        list(maps.entity_occurrence_page_name_cache.values()),
        [{"name": maps.module_page_map[path], "path": path, "docstring": data.get("module_docstring", "")}
         for path, data in inventory.items()],
        retired_entity_pages=retired, architecture_entries=architecture, api_contracts_present=api,
        guide_entries=guides, infra_entries=infrastructure, log_present=log_present,
        workflow_entries=[
            *({"name": Path(path).stem, "entry": row["entry"]} for path, row in workflows.items()),
            *({"name": Path(path).stem, "entry": entry} for path, entry in others.items()
              if path.startswith(f"{PageKind.WORKFLOWS.value}/")),
        ],
        flow_entries=[
            *({"id": row["id"], "category": row["category"], "entry": row["symbol"]} for row in flows.values()),
            *({"id": Path(path).stem, "category": Path(path).stem.partition("-")[0], "entry": entry}
              for path, entry in others.items() if path.startswith(f"{PageKind.FLOWS.value}/")),
        ],
    )


def project_views(
    endpoint: DriftEndpoint, mapping: EndpointMapping, *, retained_paths: frozenset[str], scope: str,
    enabled: frozenset[PageKind], prior: DriftEndpoint | None = None, wiki_dir: str = "wiki",
    accepted_manifest: SyncManifest | None = None, data_flow: bool = True,
    dependency_graph_detail: str = "auto", limits: LookupLimits = LookupLimits(),
) -> ViewProjection:
    """Consume only after snapshot verification and alongside mapping coverage."""
    rule = "view-projection-" + scope
    request = Collector("projected-views", scope)
    verified_flows: dict[str, FlowVerification] = {}
    analysis: tuple[RuleFacts, ...] = ()
    targets = [p for p in mapping.views.pages if p.kind in enabled]
    pages: dict[str, str] = {}
    gaps: set[str] = set()
    excluded: set[str] = set()
    active: set[str] = set()
    verified: frozenset[str] | None = None
    infrastructure_view = _InfrastructureView([], (), {}, ())
    inapplicable: set[str] = set()
    enumerated: set[PageKind] = set()
    uncertain: set[str] = set()
    omissions: dict[str, frozenset[str]] = {}
    standing: dict[str, str] = {}

    def finish() -> ViewProjection:
        row = request.row(
            rule, observed=len(targets) + len(infrastructure_view.owners) - len(inapplicable), emitted=len(pages),
            reason=", ".join(sorted(gaps)) or None,
            recovery="Verify accepted surface inputs and repeat view generation" if gaps else None,
        )
        if "surface overview" in excluded:
            labels = {h.partition(" <!--")[0] for h in excluded if h != "surface overview"}
            if labels:
                omissions["surface overview"] = frozenset(labels)
        return ViewProjection(
            MappingProxyType({p: normalize_markdown(text) for p, text in sorted(pages.items())}),
            RuleFacts(rule, "3", (request,), (row,), limitations=tuple(gaps)),
            frozenset(excluded), verified, infrastructure_view.owners, infrastructure_view.departed,
            frozenset(enumerated),
            frozenset(portable_path_key(path) for path in active).union(uncertain),
            MappingProxyType(omissions), MappingProxyType(verified_flows), analysis,
            infrastructure_view.standing.union(standing),
        )

    source = endpoint.accepted
    expected = {p for p, outcome in source.admission.paths.items() if outcome.state == "extracted"}
    if (mapping.sha != endpoint.sha or mapping.unread or not source.admission.complete
            or expected != source.inventory.inventory.keys()
            or not set(source.snapshot.all_source_paths) <= source.admission.paths.keys()):
        gaps.add("Unbound or incomplete source inventory for views")
        return finish()
    if not targets:
        return finish()

    counts = Counter(portable_path_key(page.path) for page in targets)
    requested = {p.path: p for p in targets if counts[portable_path_key(p.path)] == 1}
    if len(requested) != len(targets):
        uncertain.update(key for key, count in counts.items() if count > 1)
        gaps.add("Ambiguous view destinations")
    try:
        with using_pack(CODE_DOCS_PACK):
            inventory = _generator_inventory(source, retained_paths)
            maps = generator._prepare_bootstrap_page_maps(inventory)
        for stems in (maps.module_page_map, maps.entity_occurrence_page_name_cache):
            if len({portable_path_key(name) for name in stems.values()}) != len(stems):
                raise ValueError("Ambiguous index destination")
        wiki = _wiki_root(prior, wiki_dir) if prior else None
    except _INPUT_ERRORS:
        gaps.add("Unavailable page maps or accepted wiki")
        return finish()
    modules = maps.module_page_map
    policies = accepted_manifest.surfaces if accepted_manifest else {}
    if any(type(policy[key]) is not bool for policy in policies.values()
           for key in ("enabled", "exclude_tests") if key in policy):
        gaps.add("Invalid accepted view policy")
        return finish()
    api = PageKind.API_CONTRACTS in enabled
    index = canonical_path(PageKind.INDEX)
    active.add(index)
    enumerated.add(PageKind.INDEX)
    architecture = []
    workflows: dict[str, dict] = {}
    flows: dict[str, dict] = {}
    contracts: dict = {}
    with using_pack(CODE_DOCS_PACK):
        if enabled.intersection(_ARCHITECTURE):
            try:
                rendered = _view_architecture(
                    endpoint, inventory, modules, policies.get("dependencies", {}), wiki, enabled,
                    dependency_graph_detail,
                )
                enumerated.update(enabled.intersection(_ARCHITECTURE))
                for kind, name in _ARCHITECTURE.items():
                    path = canonical_path(kind)
                    if kind in rendered:
                        architecture.append({"name": name, "page": kind.value})
                        active.add(path)
                        if path in requested:
                            pages[path] = rendered[kind]
                    elif path in requested:
                        inapplicable.add(path)
            except _INPUT_ERRORS:
                gaps.add("Dependency view projection failed")
                excluded.update(("surface overview", "dependency architecture"))

        if PageKind.WORKFLOWS in enabled:
            try:
                unresolved: set[str] = set()
                workflows, workflow_gaps = _view_workflows(inventory, uncertain=unresolved)
                active.update(workflows)
                uncertain.update(unresolved)
                if unresolved:
                    omissions["workflows"] = frozenset(unresolved)
                if not workflow_gaps or unresolved:
                    enumerated.add(PageKind.WORKFLOWS)
                standing.update(_standing_pages(
                    endpoint, wiki_dir, wiki, PageKind.WORKFLOWS, mapping.managed,
                    {path: row["entry_module_path"] for path, row in workflows.items()}, limits,
                ))
            except _INPUT_ERRORS:
                workflow_gaps = {"Unavailable workflow roster"}
            for path in sorted((workflows.keys() & requested.keys()) - standing.keys()):
                try:
                    workflow = workflows[path]
                    page = requested[path]
                    if (workflow["entry_module_path"] != page.source or
                            workflow["entry"] != f"{workflow['entry_module']}.{page.symbol}"):
                        raise ValueError("Workflow owner changed")
                    pages[path] = generator._generate_workflow_md(Path(path).stem, workflow, modules)
                except _INPUT_ERRORS:
                    # A rendering failure leaves the separately identified index destination intact.
                    gaps.add(f"Unverified workflow projection at {path}")
            if workflow_gaps:
                gaps.update(workflow_gaps)
                excluded.update(("surface overview", "workflows"))

        if api or PageKind.FLOWS in enabled:
            try:
                contracts = _view_contracts(endpoint, inventory, accepted_manifest)
                uncertain_flows: set[str] = set()
                detected, selected = _view_entries(
                    endpoint, inventory, contracts, policies.get("flows", {}), wiki, uncertain=uncertain_flows,
                )
                if PageKind.FLOWS in enabled:
                    enumerated.add(PageKind.FLOWS)
                    if uncertain_flows:
                        heading = generator.GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING.casefold()
                        excluded.update(("surface overview", heading))
                        omissions[heading] = frozenset(uncertain_flows)
                        uncertain.update(uncertain_flows)
                        gaps.update(f"Colliding flow owners at {path}" for path in uncertain_flows)
                    flows = selected
                    active.update(flows)
                    standing.update(_standing_pages(
                        endpoint, wiki_dir, wiki, PageKind.FLOWS, mapping.managed,
                        {path: entry["file"] for path, entry in flows.items()}, limits,
                    ))
                    # Discovery also lists entries in modules that the generator
                    # leaves out. Only the generator's own roster gets pages.
                    inapplicable.update(path for path, page in requested.items() if page.kind is PageKind.FLOWS
                                        and path not in flows and portable_path_key(path) not in uncertain_flows)
                if api:
                    enumerated.add(PageKind.API_CONTRACTS)
                    path = canonical_path(PageKind.API_CONTRACTS)
                    active.add(path)
                    if path in requested:
                        pages[path] = generator._generate_api_contracts_md(
                            generator.link_entry_point_flows(contracts, detected),
                            module_page_map=modules, entity_page_map=maps.entity_page_name_cache,
                        )
            except _INPUT_ERRORS:
                gaps.add("Unavailable or incompatible OpenAPI export or entry point roster")
                excluded.add("surface overview")
                if PageKind.FLOWS in enabled:
                    excluded.add(generator.GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING.casefold())
                if api:
                    excluded.add(generator.GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING.casefold())

        active.update(standing)
        inapplicable.update(standing.keys() & requested.keys())
        # Once the live roster is proven, unrelated gaps in index headings
        # or effect observations cannot conceal a retired flow or workflow.
        if not gaps and not requested.keys() - active - inapplicable:
            verified = frozenset(active)
        selected_pages = {path: requested[path] for path in (flows.keys() & requested.keys()) - standing.keys()}
        if selected_pages:
            failure = _NO_FLOW_EVIDENCE
            try:
                for path, text, proof, failure in _view_flow_pages(
                    endpoint, inventory, modules, flows, selected_pages, contracts if api else None, data_flow,
                    mapping.uncertain_providers,
                ):
                    if not isinstance(text, str) or not text.strip():
                        gaps.add(f"Unverified flow owner or rendering at {path}")
                        continue
                    pages[path] = text
                    if proof is not None:
                        verified_flows[path] = proof
            except _INPUT_ERRORS:
                gaps.add("Unavailable or ambiguous flow projection")
            analysis = (_flow_analysis(scope, selected_pages, verified_flows, failure, data_flow),)

        if index in requested:
            guides = []
            try:
                guides = _view_guide_entries(endpoint, wiki_dir, limits)
            except _INPUT_ERRORS:
                excluded.update(("guides", "surface overview"))
                gaps.add("Unsafe, unreadable or over-budget guide roster")
            try:
                infrastructure_view = _view_infrastructure_entries(
                    endpoint, wiki_dir, accepted_manifest, mapping.manifest, PageKind.INFRASTRUCTURE in enabled,
                    modules, limits,
                )
                enumerated.add(PageKind.INFRASTRUCTURE)
                active.update(infrastructure_view.pages)
                pages.update(infrastructure_view.pages)
                if verified is not None:
                    verified = verified.union(infrastructure_view.pages)
            except _INPUT_ERRORS:
                excluded.update(("infrastructure", "surface overview"))
                gaps.add("Missing, ambiguous or over-budget infrastructure index inputs")
            try:
                root = _wiki_root(endpoint, wiki_dir)
                # A change can contain several syncs. Only its own record knows
                # the pages that all of them have retired.
                own = mapping.manifest is not None
                retired = _index_retirements(
                    mapping.manifest if own else accepted_manifest, root if own else wiki, inventory, maps,
                    source.snapshot.captured_content_hashes,
                )
                log = locate_exact_repository_path(root, canonical_path(PageKind.LOG))
                pages[index] = _view_index(
                    inventory, maps, retired, workflows, flows, architecture, api, guides,
                    infrastructure_view.entries, standing=standing,
                    log_present=log is not None and log.is_file(),
                )
            except _INPUT_ERRORS:
                gaps.add("Unverified index entries or retired entity custody")

    if unresolved_targets := requested.keys() - pages.keys() - inapplicable:
        gaps.add(f"Unresolved enabled view targets: {named_paths(unresolved_targets)}")
    return finish()

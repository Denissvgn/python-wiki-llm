"""Reproduce code-docs global and graph views inside open_drift_snapshots.

Only the accepted profile can enable optional pages. Discovery selects which
bodies need comparison, never the live roster used for links and retirements.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType

from llm_wiki_engine.io import decode_markdown_bytes
from llm_wiki_engine.knowledge_storage import MAX_OBJECT_BYTES
from llm_wiki_engine.knowledge_storage_io import StorageReadSession
from llm_wiki_engine.markdown_sections import normalize_markdown
from llm_wiki_engine.paths import is_test_source_path
from llm_wiki_engine.section_ownership import SectionOwnership, observe_page_sections
from llm_wiki_engine.source_retirement import discover_retired_entities
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.sync_manifest import SyncManifest
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path, mcp_uri

from . import bootstrap_runtime as generator
from .domain_pack import CODE_DOCS_PACK, using_pack
from .drift_comparison import infrastructure_adapter_headings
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
from .infrastructure_sync import InfrastructureSyncPlan
from .sync_analysis import compute_sync_diff

_ARCHITECTURE = {PageKind.DEPENDENCIES: "Dependencies", PageKind.LOAD_ORDER: "Load order"}
_FLOW_STAGES = (
    ("flow-traversal", "traversal", "Calls or dispatch that static analysis cannot resolve"),
    ("flow-effects", "scoped", "Callables without verified effects in the captured trace"),
    ("flow-reachable-effects", "reachable", "Callables or dispatch without verified effects in the full closure"),
)
_INPUT_ERRORS = (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, RecursionError, OverflowError)
_NO_FLOW_EVIDENCE = "Flow evidence unavailable"


@dataclass(frozen=True)
class ViewProjection:
    pages: Mapping[str, str]
    evidence: RuleFacts
    excluded_headings: frozenset[str]
    active: frozenset[str] | None  # None cannot prove a retirement.
    infrastructure: tuple[ViewPage, ...] = ()
    enumerated: frozenset[PageKind] = frozenset()
    occupied: frozenset[str] = frozenset()
    index_omissions: Mapping[str, frozenset[str]] = field(default_factory=dict)
    flow_verification: Mapping[str, FlowVerification] = field(default_factory=dict)
    analysis: tuple[RuleFacts, ...] = ()

    def proves_absent(self, kind: PageKind, path: str) -> bool:
        """A missing projection alone cannot prove a destination was retired."""
        return kind in self.enumerated and portable_path_key(path) not in self.occupied


def _index_retirements(
    manifest: SyncManifest | None, wiki: Path | None, endpoint: DriftEndpoint,
    inventory: dict, maps: generator._BootstrapPageMaps,
) -> list[str]:
    if manifest is None:
        return []
    candidates = discover_retired_entities(manifest, inventory)
    if not candidates:
        return []
    if wiki is None:
        raise ValueError("Missing prior entity custody")
    snapshot = endpoint.accepted.snapshot
    moves = compute_sync_diff(
        manifest, inventory, str(snapshot.root), module_page_map=maps.module_page_map,
        entity_page_cache=maps.entity_page_name_cache, source_content_hashes=snapshot.hashes_for(inventory),
    ).moved_entities
    live = {portable_path_key(canonical_path(PageKind.ENTITIES, name))
            for name in maps.entity_occurrence_page_name_cache.values()}
    return [
        path for path, owner in candidates.items() if (wiki / path).is_file()
        and portable_path_key(path) not in live
        and not (owner.entity_name in moves and moves[owner.entity_name][0] == owner.source_path)
    ]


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
            if (not page.source or not page.symbol or
                    (entry["file"], entry["symbol"], entry["category"]) != (page.source, page.symbol, page.category)):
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


def _view_guide_entries(endpoint: DriftEndpoint, wiki_dir: str, limits: LookupLimits) -> list[dict]:
    """Only authored guide titles and names feed sync's generated guide list."""
    wiki = _wiki_root(endpoint, wiki_dir)
    directory = locate_exact_repository_path(wiki, PageKind.GUIDES.value)
    if directory is None:
        return []
    files = sorted(path for path in directory.iterdir() if path.name.endswith(".md"))
    if len(files) > min(limits.pages, limits.records):
        raise ValueError("Guide page budget exhausted")
    session = StorageReadSession(wiki, max_bytes=limits.bytes)
    entries = []
    with session.phase():
        for path in files:
            relative = canonical_path(PageKind.GUIDES, path.stem)
            if path != wiki / relative:
                raise ValueError("Noncanonical guide")
            remaining = min(limits.expanded_bytes, limits.bytes // 2) - session.bytes_read
            text = decode_markdown_bytes(session.read(relative, min(MAX_OBJECT_BYTES, remaining)))
            # Match sync_runtime._markdown_title without an unguarded second read.
            title = next((line.strip().lstrip("#").strip() for line in text.splitlines()
                          if line.strip().startswith("#")), "")
            entries.append({"name": path.stem, "label": title})
    session.recheck()
    return entries


def _infrastructure_inventory(endpoint: DriftEndpoint) -> dict:
    snapshot = endpoint.accepted.snapshot
    inventory = generator.get_docker_inventory(snapshot.root, source_snapshot=snapshot)
    if any(item.rel_path not in inventory for item in (*snapshot.dockerfile_candidates, *snapshot.compose_candidates)):
        raise ValueError("Missing selected Docker or Compose observations")
    for path, info in generator.get_yaml_infrastructure_inventory(snapshot.root, source_snapshot=snapshot).items():
        inventory.setdefault(path, info)
    return inventory


def _verify_changed_actions(
    plan: InfrastructureSyncPlan, endpoint: DriftEndpoint, prior: DriftEndpoint | None,
    manifest: SyncManifest | None, wiki_dir: str, limits: LookupLimits,
) -> None:
    """Reconstruct only existing GitHub Actions with proven unchanged custody."""
    if (prior is None or manifest is None or not prior.source_present or not endpoint.source_present
            or prior.profile != endpoint.profile or not prior.accepted.admission.complete
            or plan.new_sources or plan.next_state["tombstones"]):
        raise ValueError("Unverified changed infrastructure custody")
    previous, current = prior.accepted.snapshot, endpoint.accepted.snapshot
    extracted = {path for path, row in prior.accepted.admission.paths.items() if row.state == "extracted"}
    if (extracted != prior.accepted.inventory.inventory.keys()
            or not set(previous.all_source_paths) <= prior.accepted.admission.paths.keys()
            or previous.source_selection_identity != current.source_selection_identity
            or previous.source_selection_inputs != current.source_selection_inputs
            or previous.gitignore_fingerprint != current.gitignore_fingerprint):
        raise ValueError("Unverified infrastructure selection")
    old_inventory = _infrastructure_inventory(prior)
    historical = generator.build_infrastructure_sync_plan(
        previous, old_inventory, generation_inputs=manifest.generation_inputs,
    )
    if (historical.has_changes or historical.next_state["tombstones"]
            or historical.current_sources != plan.prior_sources
            or historical.next_state["discovery"] != plan.next_state["discovery"]
            or len({portable_path_key(str(row["page_path"])) for row in historical.current_sources.values()})
            != len(historical.current_sources)):
        raise ValueError("Unverified historical infrastructure observations")

    wiki = _wiki_root(prior, wiki_dir)
    session = StorageReadSession(wiki, max_bytes=limits.bytes)
    with session.phase():
        for path in plan.changed_sources:
            old, new = old_inventory[path], plan.inventory[path]
            # The persisted adapter `yaml_format` does not identify a concrete
            # family. Both independently parsed endpoints must prove the same
            # GitHub Action format, with the original collision-free path.
            if (any(info.get("type") != "yaml_format" or info.get("yaml_format") != "github_action"
                    or info.get("advisories") for info in (old, new))
                    or not previous.path_is_effectively_selected(path) or not current.path_is_effectively_selected(path)):
                raise ValueError("Incompatible changed infrastructure adapter")
            destination = generator.build_infrastructure_page_map([path])[path]
            if any(records[path]["page_path"] != destination
                   for records in (historical.current_sources, plan.current_sources)):
                raise ValueError("Changed infrastructure destination")
            if locate_exact_repository_path(wiki, destination) is None:
                raise ValueError("Missing accepted infrastructure page")
            remaining = min(limits.expanded_bytes, limits.bytes // 2) - session.bytes_read
            if remaining <= 0:
                raise ValueError("Accepted infrastructure page read budget exhausted")
            text = decode_markdown_bytes(session.read(destination, min(MAX_OBJECT_BYTES, remaining)))
            # Prove the entire generated preamble from the accepted source.
            # Looking for literal labels misses alternate Markdown spellings
            # of competing owners. Authored Notes are outside this preamble.
            expected = generator._generate_infrastructure_md(path, old)
            header = normalize_markdown(text).partition("\n## ")[0].rstrip()
            if header != normalize_markdown(expected).partition("\n## ")[0].rstrip():
                raise ValueError("Unverified accepted infrastructure page binding")
    session.recheck()


def _view_infrastructure_entries(
    endpoint: DriftEndpoint, wiki_dir: str, manifest: SyncManifest | None, required: bool,
    modules: dict[str, str], limits: LookupLimits, gaps: set[str], prior: DriftEndpoint | None,
) -> tuple[list[dict], tuple[ViewPage, ...], dict[str, str]]:
    """Derive new destinations from source even before the first page exists."""
    wiki = _wiki_root(endpoint, wiki_dir)
    directory = locate_exact_repository_path(wiki, PageKind.INFRASTRUCTURE.value)
    existing = {p.relative_to(wiki).as_posix() for p in directory.iterdir()
                if p.suffix == ".md" and p.is_file()} if directory else set()
    snapshot = endpoint.accepted.snapshot
    inventory = _infrastructure_inventory(endpoint)
    plan = generator.build_infrastructure_sync_plan(
        snapshot, inventory, generation_inputs=manifest.generation_inputs if manifest else None,
    )
    # A new source needs a page even if the candidate omits both it and its
    # manifest entry. Changed source observations need a stable owner proof.
    additions_or_changes = len(plan.new_sources) + len(plan.changed_sources)
    if plan.affected_count != additions_or_changes or (plan.has_changes and not additions_or_changes):
        raise ValueError("Changed or ambiguous infrastructure inputs")
    if not inventory and not existing and not required:
        return [], (), {}
    if manifest is None or not inventory:
        raise ValueError("Missing infrastructure custody")
    paths = {str(record["page_path"]) for record in plan.current_sources.values()}
    prior_paths = {str(record["page_path"]) for record in plan.prior_sources.values()}
    if (not prior_paths <= existing <= paths or len({portable_path_key(p) for p in paths}) != len(inventory)
            or len(paths) > min(limits.pages, limits.records)):
        raise ValueError("Incomplete or ambiguous infrastructure destinations")
    if plan.changed_sources:
        _verify_changed_actions(plan, endpoint, prior, manifest, wiki_dir, limits)
    unsupported = generator.unsupported_source_summary(
        snapshot, supported_languages=endpoint.accepted.inventory.statuses,
    )
    entries, owners, pages = [], [], {}
    for path, info in sorted(inventory.items()):
        destination = str(plan.current_sources[path]["page_path"])
        name = Path(destination).stem
        kind = PageKind.INFRASTRUCTURE
        if destination != canonical_path(kind, name):
            raise ValueError("Noncanonical infrastructure destination")
        locator = mcp_uri(kind, name)
        markdown = generator._generate_infrastructure_md(path, info, modules, unsupported)
        # A YAML adapter may emit headings outside the section ownership
        # policy. Keep the known page, its index link and unrelated obligations.
        sections = observe_page_sections(markdown, locator, kind).sections
        adapter = infrastructure_adapter_headings(markdown)
        if any(s.level == 2 and s.ownership is SectionOwnership.UNKNOWN
               and (s.title or "").casefold() not in adapter for s in sections):
            gaps.add(f"Unsupported generated infrastructure heading at {destination}")
        entries.append({"name": name, "type": info["type"],
                        "label": generator.infrastructure_display_label(path, info)})
        owners.append(ViewPage(destination, kind, locator, (), source=path))
        pages[destination] = markdown
    return entries, tuple(owners), pages


def _view_index(
    inventory: dict, maps: generator._BootstrapPageMaps, retired: list[str], workflows: dict,
    flows: dict, architecture: list[dict], api: bool, guides: list[dict], infrastructure: list[dict],
    *, log_present: bool,
) -> str:
    return generator._generate_index_md(
        list(maps.entity_occurrence_page_name_cache.values()),
        [{"name": maps.module_page_map[path], "path": path, "docstring": data.get("module_docstring", "")}
         for path, data in inventory.items()],
        retired_entity_pages=retired, architecture_entries=architecture, api_contracts_present=api,
        guide_entries=guides, infra_entries=infrastructure, log_present=log_present,
        workflow_entries=[{"name": Path(path).stem, "entry": row["entry"]} for path, row in workflows.items()],
        flow_entries=[{"id": row["id"], "category": row["category"], "entry": row["symbol"]}
                      for row in flows.values()],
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
    infrastructure_owners: tuple[ViewPage, ...] = ()
    inapplicable: set[str] = set()
    enumerated: set[PageKind] = set()
    uncertain: set[str] = set()
    omissions: dict[str, frozenset[str]] = {}

    def finish() -> ViewProjection:
        row = request.row(
            rule, observed=len(targets) + len(infrastructure_owners) - len(inapplicable), emitted=len(pages),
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
            frozenset(excluded), verified, infrastructure_owners, frozenset(enumerated),
            frozenset(portable_path_key(path) for path in active).union(uncertain),
            MappingProxyType(omissions), MappingProxyType(verified_flows), analysis,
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
            except _INPUT_ERRORS:
                workflow_gaps = {"Unavailable workflow roster"}
            for path in sorted(workflows.keys() & requested.keys()):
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
                    omitted = {canonical_path(PageKind.FLOWS, e["id"]) for e in detected} - flows.keys()
                    inapplicable.update(omitted & requested.keys())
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

        # Once the live roster is proven, unrelated gaps in index headings
        # or effect observations cannot conceal a retired flow or workflow.
        if not gaps and not requested.keys() - active - inapplicable:
            verified = frozenset(active)
        selected_pages = {path: requested[path] for path in flows.keys() & requested.keys()}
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
            infrastructure = []
            try:
                infrastructure, infrastructure_owners, infrastructure_pages = _view_infrastructure_entries(
                    endpoint, wiki_dir, accepted_manifest, PageKind.INFRASTRUCTURE in enabled,
                    modules, limits, gaps, prior,
                )
                enumerated.add(PageKind.INFRASTRUCTURE)
                active.update(infrastructure_pages)
                pages.update(infrastructure_pages)
                if verified is not None:
                    verified = verified.union(infrastructure_pages)
            except _INPUT_ERRORS:
                excluded.update(("infrastructure", "surface overview"))
                gaps.add("Changed, missing, ambiguous or over-budget infrastructure index inputs")
            try:
                retired = _index_retirements(accepted_manifest, wiki, endpoint, inventory, maps)
                log = locate_exact_repository_path(_wiki_root(endpoint, wiki_dir), canonical_path(PageKind.LOG))
                pages[index] = _view_index(
                    inventory, maps, retired, workflows, flows, architecture, api, guides, infrastructure,
                    log_present=log is not None and log.is_file(),
                )
            except _INPUT_ERRORS:
                gaps.add("Unverified index entries or retired entity custody")

    if requested.keys() - pages.keys() - inapplicable:
        gaps.add("Unresolved enabled view targets")
    return finish()

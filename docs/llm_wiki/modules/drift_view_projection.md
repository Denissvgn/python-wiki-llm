# drift_view_projection Module

**Path:** `src/llm_wiki_cli/services/drift_view_projection.py`

## Description

Reproduce code-docs global and graph views inside open_drift_snapshots.

Only the accepted profile can enable optional pages. Discovery selects which
bodies need comparison, never the live roster used for links and retirements.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `bootstrap_runtime` |
| `.domain_pack` | `CODE_DOCS_PACK`, `using_pack` |
| `.drift_admission` | `named_paths` |
| `.drift_evidence` | `Collector`, `discovery_evidence` |
| `.drift_facts` | `RuleFacts` |
| `.drift_lookups` | `LookupLimits` |
| `.drift_mapping` | `EndpointMapping` |
| `.drift_owners` | `_generator_inventory` |
| `.drift_reachability` | `Owner`, `_declarations`, `_scripts` |
| `.drift_sections` | `_wiki_root` |
| `.drift_snapshots` | `DriftEndpoint` |
| `.drift_traversal` | `FlowVerification`, `TraversalBudgetError`, `build_flow_verifier` |
| `.drift_views` | `ViewPage`, `_workflows` |
| `.entrypoints` | `build_flow_context` |
| `.extraction_service` | `AmbiguousWorkflowOwner`, `_allocated_workflows` |
| `.infrastructure_sync` | `InfrastructureSyncPlan`, `infrastructure_page_names`, `infrastructure_tombstone_markdown` |
| `.sync_transitions` | `source_page_custody` |
| `.workflow_migration` | `has_generated_surface_shape` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Collection`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_storage` | `MAX_OBJECT_BYTES` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.markdown_sections` | `normalize_markdown` |
| `llm_wiki_engine.paths` | `is_test_source_path` |
| `llm_wiki_engine.source_retirement` | `discover_retired_entities` |
| `llm_wiki_engine.source_selection` | `locate_exact_repository_path` |
| `llm_wiki_engine.sync_manifest` | `SyncManifest` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path`, `mcp_uri` |
| `pathlib` | `Path` |
| `re` | `re` |
| `types` | `MappingProxyType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_view_projection.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_view_projection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (1) |
| Outbound | `src` (28) |

> All 29 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ViewProjection](../entities/ViewProjection.md) | 60 | — | — |
| [_InfrastructureView](../entities/InfrastructureView.md) | 389 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_index_retirements` | `(manifest: SyncManifest \| None, wiki: Path \| None, inventory: dict, maps: generator._BootstrapPageMaps, source_content_hashes: Mapping[str, str]) -> list[str]` | — | Return the retired pages that the index lists after a sync of this recorded state. |
| `_view_contracts` | `(endpoint: DriftEndpoint, inventory: dict, manifest: SyncManifest \| None) -> dict` | — | — |
| `_view_entries` | `(endpoint: DriftEndpoint, inventory: dict, contracts: dict, policy: dict, wiki: Path \| None, *, uncertain: set[str]) -> tuple[list[dict], dict[str, dict]]` | — | — |
| `_view_workflows` | `(inventory: dict, *, uncertain: set[str] \| None = None) -> tuple[dict[str, dict], set[str]]` | — | — |
| `_standing_pages` | `(endpoint: DriftEndpoint, wiki_dir: str, former: Path \| None, kind: PageKind, managed: Mapping[str, str] \| None, live: Mapping[str, str \| None], limits: LookupLimits) -> dict[str, str]` | — | Read the flow or workflow pages that a sync lists, but never writes again. |
| `_standing_entry` | `(text: str) -> str` | — | — |
| `_view_architecture` | `(endpoint: DriftEndpoint, inventory: dict, modules: dict, policy: dict, wiki: Path \| None, enabled: frozenset[PageKind], detail: str) -> dict[PageKind, str]` | — | — |
| `_view_flow_pages` | `(endpoint: DriftEndpoint, inventory: dict, modules: dict, flows: dict[str, dict], selected: Mapping[str, ViewPage], contracts: dict \| None, data_flow: bool, uncertain_providers: frozenset[Owner])` | — | Share one graph across the affected entries without limiting the input roster. |
| `_flow_analysis` | `(scope: str, roster: Collection[str], proofs: Mapping[str, FlowVerification], failure: str, data_flow: bool) -> RuleFacts` | — | Count the flows that static analysis could follow to the end. |
| `_read_pages` | `(wiki: Path, paths: list[str], limits: LookupLimits) -> dict[str, str]` | — | Read committed pages twice within one budget. An edit in between is an error. |
| `_markdown_title` | `(text: str) -> str` | — | Match sync_runtime._markdown_title without an unguarded second read. |
| `_preamble` | `(text: str) -> str` | — | — |
| `_view_guide_entries` | `(endpoint: DriftEndpoint, wiki_dir: str, limits: LookupLimits) -> list[dict]` | — | Only authored guide titles and names feed sync's generated guide list. |
| `_infrastructure_inventory` | `(endpoint: DriftEndpoint) -> dict` | — | — |
| `_infrastructure_page` | `(path: str, source: str) -> ViewPage` | — | — |
| `_infrastructure_history` | `(plan: InfrastructureSyncPlan) -> dict[str, dict[str, object]]` | — | Return every source that the previous state knew and this commit no longer has. |
| `_removal_notice` | `(page: str, text: str, inventory: Mapping[str, dict]) -> tuple[str, str] \| None` | — | Recognize the page that a sync keeps for a removed file, whatever state recorded it. |
| `_view_infrastructure_entries` | `(endpoint: DriftEndpoint, wiki_dir: str, manifest: SyncManifest \| None, own: SyncManifest \| None, required: bool, modules: dict[str, str], limits: LookupLimits) -> _InfrastructureView` | — | Project every infrastructure page that a sync of this commit writes, keeps or deletes. |
| `_view_index` | `(inventory: dict, maps: generator._BootstrapPageMaps, retired: list[str], workflows: dict, flows: dict, architecture: list[dict], api: bool, guides: list[dict], infrastructure: list[dict], *, standing: Mapping[str, str], log_present: bool) -> str` | — | — |
| `project_views` | `(endpoint: DriftEndpoint, mapping: EndpointMapping, *, retained_paths: frozenset[str], scope: str, enabled: frozenset[PageKind], prior: DriftEndpoint \| None = None, wiki_dir: str = 'wiki', accepted_manifest: SyncManifest \| None = None, data_flow: bool = True, dependency_graph_detail: str = 'auto', limits: LookupLimits = LookupLimits()) -> ViewProjection` | — | Consume only after snapshot verification and alongside mapping coverage. |

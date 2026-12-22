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
| `.drift_comparison` | `infrastructure_adapter_headings` |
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
| `.infrastructure_sync` | `InfrastructureSyncPlan` |
| `.sync_analysis` | `compute_sync_diff` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Collection`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_storage` | `MAX_OBJECT_BYTES` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.markdown_sections` | `normalize_markdown` |
| `llm_wiki_engine.paths` | `is_test_source_path` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `observe_page_sections` |
| `llm_wiki_engine.source_retirement` | `discover_retired_entities` |
| `llm_wiki_engine.source_selection` | `locate_exact_repository_path` |
| `llm_wiki_engine.sync_manifest` | `SyncManifest` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path`, `mcp_uri` |
| `pathlib` | `Path` |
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
| [ViewProjection](../entities/ViewProjection.md) | 56 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_index_retirements` | `(manifest: SyncManifest \| None, wiki: Path \| None, endpoint: DriftEndpoint, inventory: dict, maps: generator._BootstrapPageMaps) -> list[str]` | — | — |
| `_view_contracts` | `(endpoint: DriftEndpoint, inventory: dict, manifest: SyncManifest \| None) -> dict` | — | — |
| `_view_entries` | `(endpoint: DriftEndpoint, inventory: dict, contracts: dict, policy: dict, wiki: Path \| None, *, uncertain: set[str]) -> tuple[list[dict], dict[str, dict]]` | — | — |
| `_view_workflows` | `(inventory: dict, *, uncertain: set[str] \| None = None) -> tuple[dict[str, dict], set[str]]` | — | — |
| `_view_architecture` | `(endpoint: DriftEndpoint, inventory: dict, modules: dict, policy: dict, wiki: Path \| None, enabled: frozenset[PageKind], detail: str) -> dict[PageKind, str]` | — | — |
| `_view_flow_pages` | `(endpoint: DriftEndpoint, inventory: dict, modules: dict, flows: dict[str, dict], selected: Mapping[str, ViewPage], contracts: dict \| None, data_flow: bool, uncertain_providers: frozenset[Owner])` | — | Share one graph across the affected entries without limiting the input roster. |
| `_flow_analysis` | `(scope: str, roster: Collection[str], proofs: Mapping[str, FlowVerification], failure: str, data_flow: bool) -> RuleFacts` | — | Count the flows that static analysis could follow to the end. |
| `_view_guide_entries` | `(endpoint: DriftEndpoint, wiki_dir: str, limits: LookupLimits) -> list[dict]` | — | Only authored guide titles and names feed sync's generated guide list. |
| `_infrastructure_inventory` | `(endpoint: DriftEndpoint) -> dict` | — | — |
| `_verify_changed_actions` | `(plan: InfrastructureSyncPlan, endpoint: DriftEndpoint, prior: DriftEndpoint \| None, manifest: SyncManifest \| None, wiki_dir: str, limits: LookupLimits) -> None` | — | Reconstruct only existing GitHub Actions with proven unchanged custody. |
| `_view_infrastructure_entries` | `(endpoint: DriftEndpoint, wiki_dir: str, manifest: SyncManifest \| None, required: bool, modules: dict[str, str], limits: LookupLimits, gaps: set[str], prior: DriftEndpoint \| None) -> tuple[list[dict], tuple[ViewPage, ...], dict[str, str]]` | — | Derive new destinations from source even before the first page exists. |
| `_view_index` | `(inventory: dict, maps: generator._BootstrapPageMaps, retired: list[str], workflows: dict, flows: dict, architecture: list[dict], api: bool, guides: list[dict], infrastructure: list[dict], *, log_present: bool) -> str` | — | — |
| `project_views` | `(endpoint: DriftEndpoint, mapping: EndpointMapping, *, retained_paths: frozenset[str], scope: str, enabled: frozenset[PageKind], prior: DriftEndpoint \| None = None, wiki_dir: str = 'wiki', accepted_manifest: SyncManifest \| None = None, data_flow: bool = True, dependency_graph_detail: str = 'auto', limits: LookupLimits = LookupLimits()) -> ViewProjection` | — | Consume only after snapshot verification and alongside mapping coverage. |

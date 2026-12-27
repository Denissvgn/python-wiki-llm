# drift_sections Module

**Path:** `src/llm_wiki_cli/services/drift_sections.py`

## Description

Discover committed wiki sections for source-relative selectors on one endpoint.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `drift_lookups` |
| `.change_selection` | `_safe_diff_path` |
| `.documentation_queries` | `surface_page_records` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_lookups` | `DriftLookups`, `LookupBudgetError`, `LookupLimits`, `LookupPartition`, `LookupSnapshot`, `Row` |
| `.drift_section_budget` | `SectionBudget` |
| `.drift_snapshots` | `DriftEndpoint` |
| `.governed_names` | `names_by_identity` |
| `.sync_analysis` | `SyncOwnershipError`, `_RecordedEntityPages`, `_recorded_entity_pages` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Callable`, `Iterable`, `Mapping`, `Set` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine` | `knowledge_storage_access` |
| `llm_wiki_engine.canonical_json` | `compact_bytes` |
| `llm_wiki_engine.immutable` | `freeze` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_artifacts` | `KnowledgeArtifactError`, `_decode_json_object`, `validate_surface_index_bytes` |
| `llm_wiki_engine.knowledge_governance` | `GOVERNANCE_FILENAME`, `parse_governance_ledger` |
| `llm_wiki_engine.knowledge_model` | `_parse_bundle` |
| `llm_wiki_engine.knowledge_packs` | `PACKED_SCHEMAS`, `open_knowledge_store` |
| `llm_wiki_engine.knowledge_storage` | `LOGICAL_SCHEMA`, `MAX_EXPANDED_BYTES`, `ROOT_FILENAME`, `KnowledgeStorageError`, `canonical_bytes`, `digest` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.maintenance_projection` | `BINDING_KEY`, `validate_maintenance_binding` |
| `llm_wiki_engine.maintenance_protocol` | `ADOPTION_FILENAME` |
| `llm_wiki_engine.maintenance_state` | `maintenance_state_hash` |
| `llm_wiki_engine.manifest_storage` | `ManifestStoreReader` |
| `llm_wiki_engine.section_ownership` | `observe_page_sections` |
| `llm_wiki_engine.source_selection` | `locate_exact_repository_path` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME`, `PRODUCER_BASIS_INCOMPATIBLE`, `SyncManifest`, `SyncManifestError` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME` |
| `pathlib` | `Path` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_sections.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_sections.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (5) |
| Outbound | `src` (28) |

> All 33 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ObservedSection](../entities/ObservedSection.md) | 62 | — | One exact page/section coordinate. A governance UID belongs to the page. |
| [SectionDiscovery](../entities/SectionDiscovery.md) | 79 | — | Only verified negative lookups appear in missing. Failed reads stay unknown. |
| [_Owners](../entities/Owners.md) | 289 | — | — |
| [RecordedOwnership](../entities/RecordedOwnership.md) | 328 | — | — |
| [OwnerFailure](../entities/OwnerFailure.md) | 361 | — | Keep the original failed charge instead of retrying an unavailable basis. |
| [SectionContinuation](../entities/SectionContinuation.md) | 527 | — | Single-use, in-process cursor. Never accept serialized state as evidence. |
| [_SectionRun](../entities/SectionRun.md) | 565 | — | Advance the source selector cursor only after its whole join succeeds. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_wiki_root` | `(endpoint: DriftEndpoint, wiki_dir: str) -> Path` | — | — |
| `_bound` | `(session: StorageReadSession, path: str, expected: str) -> bytes` | — | — |
| `_check_budget` | `(work: dict[str, int], field: str, count: int, maximum: int) -> None` | — | — |
| `_owner_count` | `(raw: bytes, fields: set[str] \| None = None) -> int` | — | Preflight canonical owner maps and arrays without constructing their values. |
| `_verify_owner_root` | `(session: StorageReadSession, manifest: SyncManifest, root: bytes, payload: Row, limits: LookupLimits, work: dict[str, int], decoded: int) -> None` | — | Validate evaluated ownership even when no source selection follows. |
| `_owners` | `(session: StorageReadSession, limits: LookupLimits, work: dict[str, int], decoded: int) -> tuple[SyncManifest, Mapping[str, Row], dict[str, str], dict[str, set[str]], LookupSnapshot, Mapping[str, Row], str]` | — | Bind the independent owner roster to the generation paged by the lookup. |
| `_identity` | `(endpoint: DriftEndpoint) -> str` | — | — |
| `_load_owners` | `(endpoint: DriftEndpoint, budget: SectionBudget) -> _Owners` | — | — |
| `read_recorded_ownership` | `(endpoint: DriftEndpoint, wiki_dir: str, *, limits: LookupLimits = LookupLimits(), on_failure: Callable[[OwnerFailure], None] \| None = None) -> RecordedOwnership \| None` | — | Use only the accepted base to seed empty-module retention. |
| `_consistent_owner` | `(manifest: SyncManifest, page: Row, source: str, concept: Row \| None, uid: str \| None, derived: list[str], fallback: str \| None) -> bool` | — | — |
| `_join` | `(session: StorageReadSession, result: DriftLookups, selected: set[str], limits: LookupLimits, work: dict[str, int], owners: _Owners, decoded: int) -> tuple[list[ObservedSection], list[str]]` | — | — |
| `_binding` | `(endpoint: DriftEndpoint, paths: tuple[str, ...], wiki: Path, scope: str, rule: str, limits: LookupLimits, owners: _Owners) -> str` | — | — |
| `_partition_ends` | `(paths: tuple[str, ...], owners: _Owners, flat: bool) -> tuple[int, ...]` | — | Partition ordered selectors before loading any source relationships. |
| `discover_sections` | `(endpoint: DriftEndpoint, paths: Iterable[str], *, wiki_dir: str, scope: str, rule: str = 'section-lookup', page_size: int = 100, limits: LookupLimits = LookupLimits(), recorded: RecordedOwnership \| OwnerFailure \| None = None, pause_after: int \| None = None, continuation: SectionContinuation \| None = None) -> SectionDiscovery` | — | Read only the endpoint's repository-relative wiki. Selectors are source-relative. |

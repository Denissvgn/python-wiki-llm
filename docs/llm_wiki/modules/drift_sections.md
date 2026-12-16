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
| `.drift_lookups` | `DriftLookups`, `LookupLimits`, `LookupSnapshot`, `Row` |
| `.drift_snapshots` | `DriftEndpoint` |
| `.sync_analysis` | `SyncOwnershipError`, `_recorded_entity_pages` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass` |
| `llm_wiki_engine.canonical_json` | `compact_bytes` |
| `llm_wiki_engine.immutable` | `freeze` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_artifacts` | `KnowledgeArtifactError`, `_decode_json_object`, `validate_surface_index_bytes` |
| `llm_wiki_engine.knowledge_governance` | `GOVERNANCE_FILENAME`, `parse_governance_ledger` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES`, `MAX_OBJECT_BYTES`, `ROOT_FILENAME`, `KnowledgeStorageError`, `digest` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.section_ownership` | `observe_page_sections` |
| `llm_wiki_engine.source_selection` | `locate_exact_repository_path` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME`, `SyncManifest`, `SyncManifestError` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME` |
| `pathlib` | `Path` |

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
| Inbound | `src` (4) |
| Outbound | `src` (19) |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ObservedSection](../entities/ObservedSection.md) | 44 | — | One exact page/section coordinate. A governance UID belongs to the page. |
| [SectionDiscovery](../entities/SectionDiscovery.md) | 61 | — | Only verified negative lookups appear in missing. Failed reads stay unknown. |
| [RecordedOwnership](../entities/RecordedOwnership.md) | 140 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_wiki_root` | `(endpoint: DriftEndpoint, wiki_dir: str) -> Path` | — | — |
| `_bound` | `(session: StorageReadSession, path: str, expected: str) -> bytes` | — | — |
| `_check_budget` | `(work: dict[str, int], field: str, count: int, maximum: int) -> None` | — | — |
| `_owners` | `(session: StorageReadSession, limits: LookupLimits, work: dict[str, int], snapshot: LookupSnapshot \| None = None) -> tuple[SyncManifest, Mapping[str, Row], dict[str, str], str, Mapping[str, Row]]` | — | Bind the independent owner roster to the generation paged by the lookup. |
| `read_recorded_ownership` | `(endpoint: DriftEndpoint, wiki_dir: str, *, limits: LookupLimits = LookupLimits()) -> RecordedOwnership \| None` | — | Use only the accepted base to seed empty-module retention. |
| `_consistent_owner` | `(manifest: SyncManifest, page: Row, source: str, concept: Row \| None, uid: str \| None, derived: list[str], fallback: str \| None) -> bool` | — | — |
| `_join` | `(session: StorageReadSession, result: DriftLookups, selected: set[str], limits: LookupLimits, work: dict[str, int]) -> tuple[list[ObservedSection], list[str]]` | — | — |
| `discover_sections` | `(endpoint: DriftEndpoint, paths: Iterable[str], *, wiki_dir: str, scope: str, rule: str = 'section-lookup', page_size: int = 100, limits: LookupLimits = LookupLimits()) -> SectionDiscovery` | — | Read only the endpoint's repository-relative wiki. Selectors are source-relative. |

# drift_lookups Module

**Path:** `src/llm_wiki_cli/services/drift_lookups.py`

## Description

Bound documentation impact lookups to one committed wiki generation.

## Imports

| Source | Symbols |
|--------|---------|
| `.documentation_queries` | `DocumentationGraphQueryService`, `compact_stored_knowledge_concept`, `compact_stored_source_relationship`, `surface_page_records` |
| `.drift_evidence` | `Collector`, `lookup_evidence` |
| `__future__` | `annotations` |
| `collections.abc` | `Callable`, `Iterable`, `Mapping`, `Sequence` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine` | `knowledge_storage_access` |
| `llm_wiki_engine.canonical_json` | `compact_bytes` |
| `llm_wiki_engine.contracts` | `SECTION_OWNERSHIP_EXTENSION_KEY` |
| `llm_wiki_engine.immutable` | `freeze` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_artifacts` | `KnowledgeArtifactError`, `ValidatedKnowledgeArtifacts`, `_decode_json_object`, `validate_knowledge_artifacts`, `validate_surface_index_bytes` |
| `llm_wiki_engine.knowledge_consumption` | `build_knowledge_read_view` |
| `llm_wiki_engine.knowledge_envelope` | `hash_markdown_snapshot` |
| `llm_wiki_engine.knowledge_governance` | `GOVERNANCE_FILENAME`, `parse_governance_ledger`, `validate_governance_projection` |
| `llm_wiki_engine.knowledge_loader` | `KnowledgeLoadResult` |
| `llm_wiki_engine.knowledge_model` | `KnowledgeLoadState` |
| `llm_wiki_engine.knowledge_packs` | `PACKED_SCHEMAS`, `parse_packed_root` |
| `llm_wiki_engine.knowledge_storage` | `LOGICAL_SCHEMA`, `MAX_EXPANDED_BYTES`, `MAX_OBJECT_BYTES`, `ROOT_FILENAME`, `STORE_SCHEMA`, `KnowledgeStorageError`, `KnowledgeStoreReader`, `canonical_bytes`, `digest`, `parse_store_root` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.maintenance_projection` | `validate_maintenance_projection` |
| `llm_wiki_engine.maintenance_protocol` | `ADOPTION_FILENAME` |
| `llm_wiki_engine.query_request_format` | `_portable_supplied_path` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME`, `SyncManifest`, `SyncManifestError` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME` |
| `pathlib` | `Path` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_lookups.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_lookups.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (9) |
| Outbound | `src` (21) |

> All 30 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [LookupBudgetError](../entities/LookupBudgetError.md) | 82 | `KnowledgeStorageError` | Keep actual spent work separate from rejected reservations. |
| [LookupLimits](../entities/LookupLimits.md) | 119 | — | Bounds for one capture and, separately, a complete source/section join. |
| [LookupSnapshot](../entities/LookupSnapshot.md) | 148 | — | — |
| [LookupPartition](../entities/LookupPartition.md) | 155 | — | A bounded selection inside one still-provisional section read. |
| [LookupPage](../entities/LookupPage.md) | 169 | — | — |
| [DriftLookups](../entities/DriftLookups.md) | 178 | — | — |
| [ImpactLookup](../entities/ImpactLookup.md) | 188 | — | — |
| [_Capture](../entities/Capture.md) | 207 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_budget` | `(field: str) -> LookupBudgetError` | — | — |
| `_invalid_page` | `(message: str) -> KnowledgeStorageError` | — | — |
| `check_absent_authorities` | `(session: StorageReadSession) -> None` | — | Recheck absence as well as the bytes pinned by the storage session. |
| `_verify_markdown` | `(content: bytes, path: str, expected_hash: str) -> str` | — | — |
| `_source_rows` | `(paths: Sequence[str]) -> Iterable[Row]` | — | — |
| `_ordered_rows` | `(rows: Iterable[Row]) -> tuple[Row, ...]` | — | — |
| `_full_records` | `(capture: _Capture, artifacts: ValidatedKnowledgeArtifacts, manifest: SyncManifest, paths: Sequence[str], *, include_sections: bool, compact: bool) -> tuple[dict[str, Iterable[Row]], Row]` | — | — |
| `capture_impact_lookup` | `(wiki_root: Path, paths: Sequence[str], *, limits: LookupLimits = LookupLimits(), include_sections: bool = False, compact_fallback: bool = False, partition: LookupPartition \| None = None) -> ImpactLookup` | — | Read the source selectors and all attributed rows on one committed basis. |
| `_capture_impact` | `(capture: _Capture, paths: Sequence[str], include_sections: bool, compact_fallback: bool) -> ImpactLookup` | — | — |
| `exhaust_lookup_pages` | `(read: Callable[[int, int], LookupPage], *, snapshot: LookupSnapshot, expected_records: Mapping[str, Sequence[Row]], paths: Sequence[str], page_size: int, limits: LookupLimits, progress: dict[str, int] \| None = None) -> tuple[dict[str, tuple[Row, ...]], dict[str, int]]` | — | Reconcile every result page with the capture that owns its snapshot. |
| `_match_row_bytes` | `(row: Row, expected: Row) -> int` | — | — |
| `collect_drift_lookups` | `(wiki_root: Path, paths: Iterable[str], *, rule: str, request: Collector, scope: str, page_size: int = 100, limits: LookupLimits = LookupLimits(), partition: LookupPartition \| None = None) -> DriftLookups` | — | Collect required path and section evidence for the entire supplied scope. |
| `lookup_gap` | `(rule: str, request: Collector, error: KnowledgeStorageError \| KnowledgeArtifactError \| SyncManifestError) -> Row` | — | Translate a typed lookup failure into an explicit F01 coverage gap. |

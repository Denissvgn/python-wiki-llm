# sync_manifest Module

**Path:** `src/llm_wiki_engine/sync_manifest.py`

## Description

Persistent sync state with explicit versioned maintenance adoption.

Removed-member mappings and historical tombstones outlive current source
membership. The `entity_retirement` generation input records their qualified
presentation and retained generated defaults without changing the manifest's
source-evidence schema or human lifecycle. Source-selection pruning removes the
matching retirement records before ownership preflight.

A parser-retained empty module has `empty_module: true` in its source record,
with the current content hash and normal module evidence baseline. This keeps a
physically surviving parsed module distinct from an absent source. The marker
also selects exact retention paths for future lint and live native reads.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_governance` | `governance_lock` |
| `.knowledge_reuse_format` | `REUSE_INPUT_KEY`, `validate_reuse_commitment` |
| `.knowledge_storage` | `decode_bytes`, `MAX_EXPANDED_BYTES`, `MAX_EXPANDED_BYTES`, `KnowledgeStorageError` |
| `.knowledge_storage_io` | `StorageReadSession`, `read_guarded` |
| `.layout` | `DEFAULT_LAYOUT` |
| `.maintenance_state` | `validate_maintenance_state`, `maintenance_state_hash`, `validate_maintenance_state`, `maintenance_state_hash`, `validate_maintenance_state` |
| `.manifest_storage` | `ManifestStoreReader`, `build_manifest_store`, `current_manifest_format` |
| `.source_retirement` | `read_entity_retirement_state`, `with_entity_retirement_state` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Collection`, `Iterable`, `Mapping` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `json` | `json` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_guarded_bytes`, `ensure_guarded_directory` |
| `llm_wiki_engine.integrations` | `provider` |
| `llm_wiki_engine.io` | `write_json_atomic` |
| `llm_wiki_engine.knowledge_evidence` | `ENTITY_OBSERVATION_SCOPE`, `MODULE_OBSERVATION_SCOPE`, `ConceptObservationBasis`, `formatted_json_text`, `hash_file`, `is_valid_sha256`, `semantic_hash_for_file` |
| `llm_wiki_engine.source_selection` | `SourceSelectionError`, `SourceSelectionPolicy`, `path_is_selected`, `source_selection_identity_from_generation_inputs`, `source_selection_inputs_from_generation_inputs` |
| `llm_wiki_engine.validation` | `require_exact_fields`, `require_mapping`, `require_repository_relative_path` |
| `pathlib` | `Path` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/sync_manifest.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/sync_manifest.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (65) |
| Outbound | `src` (14) |

> All 77 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SyncManifestError](../entities/SyncManifestError.md) | 67 | `ValueError` | Field-specific validation failure for decoded manifest state. |
| [SourceSelectionPruneResult](../entities/SourceSelectionPruneResult.md) | 78 | — | Manifest state removed because it falls outside a selected source set. |
| [ManifestPageSource](../entities/ManifestPageSource.md) | 154 | — | Last observed source coordinate for one module or entity page. |
| [ManifestEvidenceBaseline](../entities/ManifestEvidenceBaseline.md) | 259 | — | Known or explicitly unknown evidence for one active concept page. |
| [ManifestTombstone](../entities/ManifestTombstone.md) | 364 | — | Evidence retained for a stale module/entity page. |
| [ManifestArtifactHashes](../entities/ManifestArtifactHashes.md) | 453 | — | All-or-none exact-byte commitment to the generated artifact set. |
| [SyncManifest](../entities/SyncManifest.md) | 922 | — | Operational state; maintenance is present only after explicit adoption. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `current_pack` | `()` | — | The host's active domain pack, which classifies sources and names pages. |
| `_validate_reason` | `(value: object, field_name: str) -> str` | — | — |
| `_validate_repository_path` | `(value: object, field_name: str) -> str` | — | — |
| `_validate_concept_page_path` | `(value: object, field_name: str) -> str` | — | — |
| `_validate_exact_keys` | `(value: Mapping[str, object], *, field_name: str, required: set[str], optional: Iterable[str] = ()) -> None` | — | — |
| `_mapping_value` | `(value: object, field_name: str) -> Mapping[str, object]` | — | — |
| `_basis_from_payload` | `(value: object, field_name: str, *, unknown_reason: str \| None) -> ConceptObservationBasis` | — | — |
| `_infer_language_from_path` | `(filepath: str) -> str \| None` | — | — |
| `_first_doc_line` | `(info: Mapping[str, Any]) -> str` | — | — |
| `_descriptions` | `(records: Iterable[Mapping[str, Any]]) -> dict[str, str]` | — | Return one description for each name, as a sync reads it from a table. |
| `_repeated_rows` | `(tables: Mapping[str, Iterable[Mapping[str, Any]]], **owner: object) -> list[dict[str, Any]]` | — | Return the descriptions of all rows with the same name in a table, in their order. |
| `_build_module_page_map` | `(inventory: Mapping[str, Mapping[str, Any]]) -> dict[str, str]` | — | — |
| `_build_entity_occurrence_page_map` | `(inventory: Mapping[str, Mapping[str, Any]], module_page_map: Mapping[str, str]) -> dict[tuple[str, str, int], str]` | — | Name entity pages with the active pack without command imports. |
| `generated_semantics_for_file` | `(filepath: str, file_data: Mapping[str, Any]) -> dict[str, Any]` | — | Return generated description fields retained by current sync behavior. |
| `retained_concept_page_paths` | `(wiki_dir: Path) -> tuple[str, ...]` | — | Return retained module/entity Markdown paths without reading page text. |
| `_page_path` | `(scope: str, page_name: object, field_name: str) -> str` | — | — |
| `_put_page_mapping` | `(mappings: dict[str, ManifestPageSource], page_path: str, mapping: ManifestPageSource) -> None` | — | — |
| `_legacy_operational_state` | `(sources: Mapping[str, Mapping[str, Any]]) -> tuple[dict[str, ManifestPageSource], dict[str, ManifestEvidenceBaseline]]` | — | — |
| `_copy_sources` | `(value: object, field_name: str) -> dict[str, dict]` | — | — |
| `_copy_mapping` | `(value: object, field_name: str) -> dict[str, object]` | — | — |
| `_captured_source_hashes` | `(inventory: Mapping[str, object], value: Mapping[str, str] \| None) -> dict[str, str] \| None` | — | Validate an optional exact-hash replacement for source file reads. |
| `unrecognised_generation_input_records` | `(generation_inputs: Mapping[str, Any]) -> tuple[str, ...]` | — | Name versioned llm-wiki generation records this writer does not know. |
| `validate_manifest_policy` | `(generation_inputs: Mapping[str, Any]) -> None` | — | Validate policy commitments without pretending to have source records. |
| `prune_manifest_for_source_selection` | `(manifest: SyncManifest, policy: SourceSelectionPolicy \| None, *, source_snapshot: SourceSnapshot \| None = None) -> SourceSelectionPruneResult` | — | Erase prior source/page state excluded by the current selection policy. |

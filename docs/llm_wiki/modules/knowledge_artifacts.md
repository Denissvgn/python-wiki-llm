# knowledge_artifacts Module

**Path:** `src/llm_wiki_engine/knowledge_artifacts.py`

## Description

Validates native projections and plans a manifest-last artifact commit. Indexed readers retain audit statistics while releasing decoder intermediates. Writers preserve adopted knowledge and manifest formats, can reuse verified compressed members from a prior capture, and can stage storage objects in a caller-owned spool without waiving validation or live commit checks.


A storage writer can reuse its operation-owned logical validation receipt,
while every physical storage object and the complete logical digest remain
validated. Surface/knowledge/manifest parity and manifest-last writes are
unchanged. The receipt is rechecked after parity evaluation so callback or
validator changes cannot publish under stale authority. Standalone reads do
not possess writer receipts and validate their actual captured bytes.

Retirement projections must exactly match the validated manifest marker,
source-page mapping and tombstone. Missing, forged, null or mismatched extensions
fail artifact validation, so ordinary native reads and storage audits cannot
silently accept a different retirement claim.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `historical_sources`, `knowledge_audit`, `knowledge_packs`, `knowledge_storage` |
| `.infrastructure_state` | `INFRASTRUCTURE_GENERATION_INPUT_KEY`, `INFRASTRUCTURE_SYNC_SCHEMA_VERSION`, `InfrastructureSyncError`, `infrastructure_evidence_by_page` |
| `.knowledge_envelope` | `EvaluatedEnvelope`, `INVENTORY_HASH_EXTENSION` |
| `.knowledge_governance` | `governance_hash_from_knowledge` |
| `.knowledge_index` | `_validated_index_data`, `_validated_index_serialization`, `validate_knowledge_index`, `_model_to_payload`, `_validator_identity`, `_require_validation_receipt`, `_require_validation_receipt`, `_ValidatedIndexReceipt`, `_validator_identity`, `_require_validation_receipt`, `_require_validation_receipt`, `_ValidatedIndexReceipt`, `_validation_callable_identity`, `_validation_module_identity`, `_validation_policy_value`, `_validator_identity`, `_has_validation_operation`, `_validated_index_receipt`, `_has_validation_operation`, `_validated_index_receipt` |
| `.knowledge_model` | `ConceptKind`, `EvidenceBasis`, `EvidenceState`, `KnowledgeIndex`, `Origin` |
| `.knowledge_packs` | `PACKED_SCHEMAS`, `PACKED_FORMATS`, `build_storage`, `open_knowledge_store`, `physical_objects`, `packed_format`, `parse_packed_root` |
| `.knowledge_reuse_format` | `validate_reuse_artifact_parity` |
| `.knowledge_storage` | `STORE_SCHEMA`, `MAX_EXPANDED_BYTES`, `GIT_FAILURE_BYTES`, `KnowledgeStorageError`, `logical_digest`, `canonical_bytes`, `digest` |
| `.knowledge_storage_io` | `StorageReadSession`, `StorageReadSession`, `read_guarded`, `read_guarded`, `read_guarded`, `_absolute_path` |
| `.layout` | `DEFAULT_LAYOUT` |
| `.maintenance_projection` | `validate_maintenance_projection`, `BINDING_KEY`, `RECORD_KEY` |
| `.maintenance_protocol` | `ADOPTION_FILENAME`, `load_adoption_marker`, `storage_writer_lock`, `guard_maintenance_owner`, `load_adoption_marker`, `storage_writer_lock` |
| `.maintenance_state` | `validate_maintenance_adoption` |
| `.manifest_storage` | `build_manifest_store`, `current_manifest_format` |
| `.source_retirement` | `SOURCE_RETIREMENT_EXTENSION_KEY`, `SourceRetirementError`, `retired_entity_mappings`, `source_retirement_projection` |
| `.storage_spool` | `SpooledArtifactWrite`, `spool_write` |
| `.sync_manifest` | `MANIFEST_FILENAME`, `SyncManifest`, `SyncManifestError` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Callable`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `enum` | `Enum` |
| `json` | `json` |
| `llm_wiki_engine` | `canonical_json` |
| `llm_wiki_engine.contracts` | `KNOWLEDGE_SCHEMA_VERSION`, `SECTION_OWNERSHIP_EXTENSION_KEY`, `TYPED_GRAPH_EXTENSION_KEY` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_guarded_bytes`, `ensure_guarded_directory` |
| `llm_wiki_engine.immutable` | `freeze` |
| `llm_wiki_engine.integrations` | `attributes` |
| `llm_wiki_engine.io` | `write_bytes_atomic` |
| `llm_wiki_engine.knowledge_evidence` | `formatted_json_bytes`, `is_valid_sha256`, `sha256_bytes`, `IMPLEMENTATION_KEY`, `DECLARATIONS_KEY` |
| `llm_wiki_engine.knowledge_graph` | `KnowledgeGraphError`, `_validate_typed_graph_concept_bindings` |
| `llm_wiki_engine.progress` | `observed_phase` |
| `llm_wiki_engine.section_ownership` | `SectionOwnershipError`, `validate_section_ownership` |
| `llm_wiki_engine.validation` | `is_portable_relative_path`, `require_exact_fields`, `require_nonnegative_int` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `WikiSurfaceError`, `canonical_path`, `iter_page_kinds`, `mcp_uri` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME`, `WIKI_SURFACE_INDEX_SCHEMA_VERSION` |
| `pathlib` | `Path` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/knowledge_artifacts.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/knowledge_artifacts.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (39) |
| Outbound | `src` (32) |

> All 67 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [KnowledgeArtifactError](../entities/KnowledgeArtifactError.md) | Class | 93 | `ValueError` | Field-specific failure while planning a generated artifact commit. |
| [ArtifactWriteState](../entities/ArtifactWriteState.md) | Enum | 103 | `str`, `Enum` | User-facing state for one planned artifact replacement. |
| [CommitStage](../entities/CommitStage.md) | Enum | 111 | `str`, `Enum` | Fault-injection points reached after each successful atomic replacement. |
| [PlannedArtifactWrite](../entities/PlannedArtifactWrite.md) | Class | 122 | — | One exact-byte action in a knowledge artifact commit. |
| [ValidatedKnowledgeArtifacts](../entities/ValidatedKnowledgeArtifacts.md) | Class | 135 | — | Validated canonical projections and their exact-byte commitments. |
| [_ArtifactValidation](../entities/ArtifactValidation.md) | Class | 156 | — | — |
| [KnowledgeCommitPlan](../entities/KnowledgeCommitPlan.md) | Class | 221 | — | A fully validated, immutable three-artifact commit plan. |
| [KnowledgeCommitResult](../entities/KnowledgeCommitResult.md) | Class | 248 | — | Outcome of a real or dry-run commit. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `require_validated_artifacts` | `(value: object) -> ValidatedKnowledgeArtifacts` | — | Require the immutable values issued by the complete artifact validator. |
| `validated_artifact_bytes` | `(value: ValidatedKnowledgeArtifacts) -> tuple[bytes, bytes]` | — | Read captured canonical bytes without serializing or reparsing models. |
| `validate_surface_index_bytes` | `(surface_index_bytes: bytes) -> Mapping[str, Any]` | — | Parse and strictly validate canonical surface-index v1 bytes. |
| `validate_knowledge_artifacts` | `(*, surface_index_bytes: bytes, knowledge_index_bytes: bytes, manifest: SyncManifest, object_reader: Callable[[str, int], bytes] \| None = None, wiki_dir: str \| Path \| None = None, max_storage_bytes: int = MAX_EXPANDED_BYTES, max_storage_expanded_bytes: int = MAX_EXPANDED_BYTES, _validation_receipt: object \| None = None, _receipt_wiki_root: Path \| None = None, _storage_validation_receipt: object \| None = None) -> ValidatedKnowledgeArtifacts` | `@observed_phase('knowledge_validation')` | Validate canonical projections, cross-artifact parity, and manifest basis. |
| `_validate_artifact_parity` | `(*, surface_payload, knowledge, canonical_payload, storage_objects, storage_statistics, surface_index_bytes, knowledge_index_bytes, manifest, validation_receipt = None, storage_validation_receipt = None, receipt_wiki_root = None, recheck = None, validator_identity = None, storage_validator_identity = None) -> ValidatedKnowledgeArtifacts` | `@observed_phase('knowledge_validation')` | Check the new cross-artifact state after its logical model is validated. |
| `_storage_validator_identity` | `() -> tuple` | — | Bind captured physical validation to its decoders, routes, and policy. |
| `_reuse_same_store_candidate` | `(*, prior, prepared_store, knowledge, surface_index_bytes, knowledge_index_bytes, manifest, storage_validation_receipt, receipt_wiki_root) -> ValidatedKnowledgeArtifacts \| None` | — | Reuse one captured store only inside its planner, after exact comparisons. |
| `build_knowledge_commit_plan` | `(wiki_dir: str \| Path, *, surface_index_bytes: bytes, knowledge_index_bytes: bytes \| None = None, manifest: SyncManifest, knowledge_format: str \| None = None, knowledge_index: KnowledgeIndex \| None = None, manifest_format: str \| None = None, prior: ValidatedKnowledgeArtifacts \| None = None, spool = None, maintenance_adoption: Mapping[str, Any] \| None = None) -> KnowledgeCommitPlan` | — | Validate and plan one manifest-last knowledge artifact commit. |
| `commit_knowledge_artifacts` | `(plan: KnowledgeCommitPlan, *, dry_run: bool = False, fault_injector: FaultInjector \| None = None, before_manifest: Callable[[], None] \| None = None) -> KnowledgeCommitResult` | `@observed_phase('artifact_commit')` | Apply *plan* in projection/projection/manifest order. |
| `_commit_flat` | `(plan, fault_injector, before_manifest = None)` | — | — |
| `_planned_write` | `(path: Path, relative_path: str, content: bytes, *, force_replace: bool = False, guarded: bool = False, spool = None) -> PlannedArtifactWrite \| SpooledArtifactWrite` | — | — |
| `current_knowledge_format` | `(wiki_dir: str \| Path) -> str` | — | Preserve an adopted format; unknown versions never silently downgrade. |
| `_commit_sharded` | `(plan: KnowledgeCommitPlan, fault: FaultInjector \| None, before_manifest: Callable[[], None] \| None = None) -> None` | — | — |
| `_apply_write` | `(artifact: PlannedArtifactWrite \| SpooledArtifactWrite, stage: CommitStage, fault_injector: FaultInjector \| None) -> None` | — | — |
| `_verify_persisted` | `(artifact: PlannedArtifactWrite \| SpooledArtifactWrite) -> None` | — | — |
| `_decode_json_object` | `(content: bytes, field: str) -> Mapping[str, Any]` | — | — |
| `_unique_json_object` | `(pairs: list[tuple[str, Any]], field: str) -> dict[str, Any]` | — | — |
| `_reject_json_constant` | `(value: str, field: str) -> None` | — | — |
| `_is_future_schema_version` | `(value: object, current: str, pattern: re.Pattern[str]) -> bool` | — | — |
| `_validate_surface_payload` | `(payload: Mapping[str, Any]) -> None` | — | — |
| `_validate_utf8_json` | `(value: object, field: str) -> None` | — | — |
| `_validate_surface_knowledge_parity` | `(surface: Mapping[str, Any], knowledge: KnowledgeIndex) -> None` | — | — |
| `_surface_page_index` | `(surface: Mapping[str, Any]) -> dict[str, tuple[int, Mapping[str, Any]]]` | — | — |
| `_validate_manifest_knowledge_parity` | `(manifest: SyncManifest, surface: Mapping[str, Any], knowledge: KnowledgeIndex) -> None` | — | — |
| `_basis_payload` | `(value: EvidenceBasis \| None) -> dict[str, Any] \| None` | — | — |
| `_validate_surface_assets` | `(surface: Mapping[str, Any], valid_page_paths: set[str]) -> None` | — | — |
| `_validate_surface_counts` | `(surface: Mapping[str, Any], surface_by_path: Mapping[str, tuple[int, Mapping[str, Any]]]) -> None` | — | — |
| `_validate_surface_asset_counts` | `(value: object, assets_value: object) -> None` | — | — |
| `_validate_surface_dependency_pages` | `(surface: Mapping[str, Any]) -> None` | — | — |
| `_validate_asset_path_list` | `(value: object, field: str) -> None` | — | — |
| `_validate_surface_flows` | `(surface: Mapping[str, Any], surface_by_path: Mapping[str, tuple[int, Mapping[str, Any]]]) -> None` | — | — |
| `_validate_optional_surface_flow_fields` | `(flow: Mapping[str, Any], field: str) -> None` | — | — |
| `_validate_surface_flow_routes` | `(value: object, field: str) -> None` | — | — |
| `_validate_surface_flow_evidence` | `(value: object, field: str) -> None` | — | — |
| `_validate_surface_flow_records` | `(value: object, field: str, schema: Mapping[str, type]) -> None` | — | — |
| `_validate_surface_keys` | `(value: Mapping[str, Any], field: str, required: set[str], optional: set[str]) -> None` | — | — |
| `_validate_exact_surface_keys` | `(value: Mapping[str, Any], field: str, expected: set[str]) -> None` | — | — |
| `_nonnegative_integer` | `(value: object, field: str) -> int` | — | — |
| `_is_safe_relative_path` | `(value: object) -> bool` | — | — |

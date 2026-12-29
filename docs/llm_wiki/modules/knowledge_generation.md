# knowledge_generation Module

**Path:** `src/llm_wiki_cli/services/knowledge_generation.py`

## Description

Shared in-memory generation planner for native knowledge artifacts.

Bootstrap, sync, migration, and repair all need to construct the same three
artifact commit from one evaluated run.  This module joins envelope evaluation,
surface indexing, knowledge indexing, and commit planning without discovering
pages, rereading source files, invoking extractors, or writing output.  The only
filesystem reads are the target-state comparisons performed by
:func:`build_knowledge_commit_plan`.


Source-derived typed graph reuse requires a validated prior artifact and exact
matching inventory, source snapshot, generation options, producer and concept
coordinates. It is independent of re-evaluating Markdown sections, semantic
hashes, links and resulting commitments. A changed basis or explicit full
rebuild materializes the graph normally; reuse does not establish semantic
correctness or widen source coverage.

Validated retired-member mappings retain tombstones even during forced unknown
reconciliation. Their namespaced concept extension is derived from the committed
retirement marker. No current source baseline is minted for a retired owner;
producer incompatibility can still downgrade historical provenance explicitly.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `module_retirement` |
| `.implementation_evidence` | `project_concept_implementations`, `analysis_hash_from_producer` |
| `.infrastructure_sync` | `InfrastructureSyncError`, `infrastructure_evidence_by_page` |
| `.knowledge_reuse` | `REUSE_EXTENSION_KEY`, `REUSE_INPUT_KEY`, `bind_reuse_commitment` |
| `.module_retirement` | `EXTENSION` |
| `.sync_analysis_cache` | `EXTENSION` |
| `.sync_transitions` | `PageTransitionPlan` |
| `__future__` | `annotations` |
| `collections.abc` | `Mapping`, `Sequence`, `Set` |
| `dataclasses` | `dataclass`, `field`, `replace`, `asdict` |
| `json` | `json` |
| `llm_wiki_engine` | `historical_sources` |
| `llm_wiki_engine.contracts` | `SECTION_OWNERSHIP_EXTENSION_KEY`, `TYPED_GRAPH_EXTENSION_KEY` |
| `llm_wiki_engine.knowledge_artifacts` | `KnowledgeArtifactError`, `KnowledgeCommitPlan`, `build_knowledge_commit_plan`, `ValidatedKnowledgeArtifacts`, `validate_surface_index_bytes`, `KnowledgeArtifactError`, `current_knowledge_format`, `require_validated_artifacts` |
| `llm_wiki_engine.knowledge_envelope` | `EvaluatedEnvelope`, `ConsumedInput`, `EnvelopeInputs`, `KnowledgeEnvelopeError`, `ProducerComponentInput`, `RepositoryEvidence`, `build_evaluated_envelope`, `build_repository_record`, `INVENTORY_HASH_EXTENSION`, `hash_inventory` |
| `llm_wiki_engine.knowledge_evidence` | `ConceptObservationBasis`, `build_entity_observation_basis`, `build_module_observation_basis`, `is_valid_sha256`, `hash_json` |
| `llm_wiki_engine.knowledge_governance` | `GovernanceLedger`, `apply_governance_projection` |
| `llm_wiki_engine.knowledge_graph` | `DEFAULT_EVIDENCE_LIMIT`, `GraphConcept`, `KnowledgeGraphError`, `KnowledgeGraphInputs`, `materialize_typed_graph` |
| `llm_wiki_engine.knowledge_index` | `KnowledgeIndexBuildError`, `KnowledgeIndexInputs`, `build_knowledge_index`, `_assemble_knowledge_index`, `_knowledge_validation_operation` |
| `llm_wiki_engine.knowledge_links` | `KnowledgeLinkError`, `collect_link_observations` |
| `llm_wiki_engine.knowledge_model` | `KnowledgeModelError`, `ProducerRecord`, `concept_kind_for_page_kind` |
| `llm_wiki_engine.knowledge_packs` | `FINE_FORMATS` |
| `llm_wiki_engine.maintenance_evidence` | `captured_observations_from_knowledge`, `follow_retained_pages`, `reconcile_pending_maintenance`, `repeat_acknowledgments`, `maintenance_transfers_from_page_plan`, `unresolved_transfer_message` |
| `llm_wiki_engine.maintenance_projection` | `project_maintenance_knowledge` |
| `llm_wiki_engine.progress` | `observed_phase`, `record_counts` |
| `llm_wiki_engine.section_ownership` | `observe_page_sections`, `section_ownership_extension` |
| `llm_wiki_engine.source_retirement` | `SOURCE_RETIREMENT_EXTENSION_KEY`, `SourceRetirementError`, `retired_entity_mappings`, `source_retirement_projection` |
| `llm_wiki_engine.sync_manifest` | `EVIDENCE_NOT_RECORDED`, `MANIFEST_REPAIR_UNAVAILABLE`, `PRODUCER_BASIS_INCOMPATIBLE`, `TOMBSTONE_UNKNOWN_PROVENANCE`, `ManifestEvidenceBaseline`, `ManifestTombstone`, `SyncManifest`, `SyncManifestError` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `WikiSurfacePage` |
| `pathlib` | `Path` |
| `typing` | `Any`, `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/knowledge_generation.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/knowledge_generation.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (2) |
| Outbound | `src` (25) |

> All 26 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [KnowledgeGenerationError](../entities/KnowledgeGenerationError.md) | 101 | `ValueError` | Field-specific failure at the shared generation-planning boundary. |
| [KnowledgeGenerationInputs](../entities/KnowledgeGenerationInputs.md) | 111 | — | Complete already-evaluated inputs for one generated artifact set. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `build_knowledge_generation_plan` | `(inputs: KnowledgeGenerationInputs) -> KnowledgeCommitPlan` | `@observed_phase('knowledge_plan')` | Construct one validated atomic commit plan from evaluated inputs. |
| `_build_knowledge_generation_plan` | `(inputs: KnowledgeGenerationInputs) -> KnowledgeCommitPlan` | — | — |
| `_writes_line_relative_links` | `(inputs: KnowledgeGenerationInputs) -> bool` | — | Return whether this wiki's storage profile writes position-stable links. |
| `_application_knowledge_extensions` | `(inputs: KnowledgeGenerationInputs, *, inventory: Mapping[str, Mapping[str, Any]], module_page_map: Mapping[str, str], occurrence_page_map: Mapping[tuple[str, str, int], str], envelope: EvaluatedEnvelope) -> dict[str, Any]` | — | Build reserved extensions from the exact final evaluated snapshot. |
| `_graph_concepts` | `(pages: Sequence[WikiSurfacePage], *, module_page_map: Mapping[str, str], occurrence_page_map: Mapping[tuple[str, str, int], str]) -> tuple[GraphConcept, ...]` | — | Project final surface coordinates into graph ownership coordinates. |
| `_preserve_unchanged_unknown_baselines` | `(baselines: Mapping[str, ConceptObservationBasis], previous: SyncManifest \| None, source_hashes: Mapping[str, str], regenerated_page_paths: frozenset[str]) -> dict[str, ConceptObservationBasis \| ManifestEvidenceBaseline]` | — | Keep unrecoverable provenance unknown until its source is regenerated. |
| `_validated_evidence_page_paths` | `(value: AbstractSet[str], current_baselines: Mapping[str, ConceptObservationBasis], field_name: str) -> frozenset[str]` | — | — |
| `_mark_untrusted_evidence` | `(current_baselines: Mapping[str, ConceptObservationBasis], selected_baselines: Mapping[str, ConceptObservationBasis \| ManifestEvidenceBaseline], untrusted_page_paths: AbstractSet[str], previous: SyncManifest \| None, source_hashes: Mapping[str, str], *, unknown_reason: str) -> tuple[dict[str, ConceptObservationBasis \| ManifestEvidenceBaseline], frozenset[str]]` | — | Avoid claiming fresh evidence for Markdown a command did not rewrite. |
| `_defer_sources_for_regeneration` | `(manifest: SyncManifest, source_paths: frozenset[str], *, unknown_reason: str) -> SyncManifest` | — | Retain page coordinates but make skipped source evidence explicitly pending. |
| `_reconcile_active_structural_evidence` | `(manifest: SyncManifest, *, active_page_paths: frozenset[str], previous: SyncManifest \| None, force_unknown: bool, unknown_reason: str) -> SyncManifest` | — | Restrict operational evidence to active Markdown structural pages. |
| `_validated_previous_producer` | `(value: ProducerRecord \| None) -> ProducerRecord \| None` | — | — |
| `_downgrade_incompatible_tombstones` | `(manifest: SyncManifest, *, current_producer: ProducerRecord, previous_producer: ProducerRecord \| None) -> SyncManifest` | — | Do not bind historical evidence to a changed same-ID producer. |
| `_prior_explicit_unknown_reason` | `(previous: SyncManifest \| None, page_path: str) -> str \| None` | — | — |
| `_validated_inventory` | `(value: object) -> dict[str, Mapping[str, Any]]` | — | — |
| `_validated_source_hashes` | `(inventory: Mapping[str, object], value: object) -> dict[str, str]` | — | — |
| `_validated_consumed_inputs` | `(inventory: Mapping[str, object], source_hashes: Mapping[str, str], value: object) -> tuple[ConsumedInput, ...]` | — | — |
| `_validated_page_maps` | `(inventory: Mapping[str, Mapping[str, Any]], module_value: object, occurrence_value: object) -> tuple[dict[str, str], dict[tuple[str, str], str], dict[tuple[str, str, int], str]]` | — | — |
| `_raise_page_map_parity` | `(field: str, expected: set[Any], actual: set[Any]) -> None` | — | — |
| `_exact_source_mapping` | `(inventory: Mapping[str, object], value: object, field: str, value_type: type) -> dict[str, Any]` | — | — |
| `_build_evidence_baselines` | `(inventory: Mapping[str, Mapping[str, Any]], source_hashes: Mapping[str, str], module_page_map: Mapping[str, str], occurrence_page_map: Mapping[tuple[str, str, int], str], extractor_refs: Mapping[str, str], completeness: Mapping[str, bool]) -> dict[str, ConceptObservationBasis]` | `@observed_phase('evidence_baselines')` | — |
| `_surface_index_bytes` | `(exact_bytes: object, payload: object) -> bytes` | — | — |
| `_next_manifest_mapping` | `(supplied: Mapping[str, Any] \| None, previous: Mapping[str, Any]) -> Mapping[str, Any]` | — | — |
| `_structural_page_paths` | `(pages: Sequence[WikiSurfacePage]) -> tuple[str, ...]` | — | — |

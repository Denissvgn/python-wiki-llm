# infrastructure_sync Module

**Path:** `src/llm_wiki_cli/services/infrastructure_sync.py`

## Description

Deterministic infrastructure discovery and incremental sync planning.

Infrastructure observations are intentionally separate from the AST inventory.
The persisted state records repository-relative source/page mappings and binds
each rendered observation to both the exact source bytes and the normalized
parser result.  It contains no timestamps, absolute paths, or source literals.

Unrecognized YAML remains a discovery record. A rejected syntax stream instead
carries `invalid-yaml` and bounded parser advisories; successful named-format
observations use the same content/observation hashes, page collision handling
and sole authored `Notes` surface as other infrastructure families.

## Imports

| Source | Symbols |
|--------|---------|
| `.infrastructure_inventory` | `infrastructure_page_name` |
| `.source_snapshot` | `SourceSnapshot` |
| `.yaml_syntax` | `load_yaml_documents` |
| `__future__` | `annotations` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.infrastructure_state` | `INFRASTRUCTURE_DISCOVERY_ROOT`, `INFRASTRUCTURE_EXTRACTOR_REF`, `INFRASTRUCTURE_GENERATION_INPUT_KEY`, `INFRASTRUCTURE_SYNC_SCHEMA_VERSION`, `InfrastructureSyncError`, `_prior_infrastructure_state`, `_record_mapping`, `_valid_page_path`, `_valid_repository_path`, `infrastructure_evidence_by_page`, `validate_infrastructure_generation_input` |
| `llm_wiki_engine.knowledge_evidence` | `ConceptObservationBasis`, `build_infrastructure_observation_basis`, `hash_json`, `is_valid_sha256` |
| `pathlib` | `PurePosixPath` |
| `typing` | `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/infrastructure_sync.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/infrastructure_sync.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (8) |
| Outbound | `src` (5) |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [InfrastructureSyncPlan](../entities/InfrastructureSyncPlan.md) | 394 | — | One immutable infrastructure regeneration plan. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `build_infrastructure_page_map` | `(source_paths: Mapping[str, object] \| tuple[str, ...] \| list[str] \| set[str]) -> dict[str, str]` | — | Return collision-safe page paths without changing legacy unique names. |
| `infrastructure_page_names` | `(source_path: str) -> tuple[str, str]` | — | Return the usual page path of one source and the path used in a collision. |
| `_source_hash` | `(snapshot: SourceSnapshot, source_path: str) -> str` | — | — |
| `_observation_hash` | `(info: Mapping[str, object]) -> str` | — | — |
| `_source_record` | `(snapshot: SourceSnapshot, source_path: str, info: Mapping[str, object], *, page_path: str) -> dict[str, object]` | — | — |
| `current_infrastructure_bases` | `(snapshot: SourceSnapshot, inventory: Mapping[str, Mapping[str, object]]) -> dict[str, ConceptObservationBasis]` | — | Build live bases keyed by source path from an evaluated inventory. |
| `_yaml_candidates` | `(snapshot: SourceSnapshot) -> tuple[str, ...]` | — | — |
| `_candidate_roots` | `(snapshot: SourceSnapshot, inventory: Mapping[str, Mapping[str, object]]) -> tuple[str, ...]` | — | — |
| `_unsupported_yaml_records` | `(snapshot: SourceSnapshot, inventory: Mapping[str, Mapping[str, object]]) -> tuple[dict[str, object], ...]` | — | — |
| `_move_key` | `(record: Mapping[str, object]) -> tuple[object, ...]` | — | — |
| `_detect_moves` | `(prior_sources: Mapping[str, Mapping[str, object]], current_sources: Mapping[str, Mapping[str, object]], removed: set[str], added: set[str]) -> dict[str, str]` | — | — |
| `_tombstone` | `(record: Mapping[str, object], *, reason: str, moved_to: str \| None = None) -> dict[str, object]` | — | — |
| `infrastructure_tombstone_markdown` | `(source_path: str, record: Mapping[str, object]) -> str` | — | Render the page that a sync keeps for a removed source. |
| `_discovery_status` | `(*, current_count: int, unsupported_count: int, candidate_count: int) -> str` | — | — |
| `_selected_prior_tombstones` | `(snapshot: SourceSnapshot, raw_tombstones: Mapping[str, Mapping[str, object]]) -> tuple[dict[str, dict[str, object]], dict[str, dict[str, object]]]` | — | Split tombstones at the policy boundary without retaining move leaks. |
| `_pruned_prior_discovery` | `(prior_state: Mapping[str, object], snapshot: SourceSnapshot, *, raw_source_count: int, selected_source_count: int) -> dict[str, object] \| None` | — | Return prior discovery metadata with out-of-policy paths removed. |
| `_deselection_only_state` | `(prior_state: Mapping[str, object], snapshot: SourceSnapshot, *, raw_prior_sources: Mapping[str, Mapping[str, object]], prior_sources: Mapping[str, Mapping[str, object]], tombstones: Mapping[str, Mapping[str, object]]) -> dict[str, object]` | — | Prune persisted records without advancing live infrastructure changes. |
| `build_infrastructure_sync_plan` | `(snapshot: SourceSnapshot, inventory: Mapping[str, Mapping[str, object]], *, generation_inputs: Mapping[str, object] \| None = None) -> InfrastructureSyncPlan` | — | Compare current infrastructure observations with persisted native state. |
| `with_infrastructure_generation_input` | `(generation_inputs: Mapping[str, object], plan: InfrastructureSyncPlan) -> dict[str, object]` | — | Return generation inputs carrying the plan's deterministic next state. |
| `with_infrastructure_deselection_generation_input` | `(generation_inputs: Mapping[str, object], plan: InfrastructureSyncPlan) -> dict[str, object]` | — | Persist only policy pruning, without advancing live infrastructure state. |

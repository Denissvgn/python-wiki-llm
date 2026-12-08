# RuntimeKnowledgeInputs

**Location:** `src/llm_wiki_cli/services/knowledge_orchestration.py:138`
**Kind:** Class
**Bases:** —
**Module:** [knowledge_orchestration](../modules/knowledge_orchestration.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Evaluated command state needed to plan one three-artifact commit.

Private optional plan/publication callbacks let an owning command assert a
stricter application boundary. Scoped sync uses the plan check before commit and
rechecks analysis inputs at artifact checkpoints. Source freshness, exact prior
commitments and the adopted writer's wiki-byte guards remain independently active;
callbacks cannot acknowledge review or replace recovery authority.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `target_wiki_dir` | `str \| Path` | *required* | — |
| `inventory` | `Mapping[str, Mapping[str, Any]]` | *required* | — |
| `surface` | `SurfaceIndexEvaluation` | *required* | — |
| `source_snapshot` | `SourceSnapshot` | *required* | — |
| `module_page_map` | `Mapping[str, str]` | *required* | — |
| `entity_occurrence_page_map` | `Mapping[tuple[str, str, int], str]` | *required* | — |
| `repository_evidence` | `RepositoryEvidence` | *required* | — |
| `inventory_complete` | `bool` | *required* | — |
| `previous_manifest` | `SyncManifest \| None` | `None` | — |
| `next_manifest` | `SyncManifest \| None` | `None` | — |
| `manifest_surfaces` | `Mapping[str, Mapping[str, Any]] \| None` | `None` | — |
| `manifest_generation_inputs` | `Mapping[str, object] \| None` | `None` | — |
| `unknown_evidence_reason` | `str` | `EVIDENCE_NOT_RECORDED` | — |
| `force_unknown_evidence` | `bool` | `False` | — |
| `untrusted_evidence_page_paths` | `AbstractSet[str]` | `frozenset()` | — |
| `rendered_module_hashes` | `dict[str, str]` | `field(default_factory=dict)` | — |
| `regenerated_evidence_page_paths` | `AbstractSet[str]` | `frozenset()` | — |
| `analysis_components` | `Mapping[str, Any] \| None` | `None` | — |
| `maintenance_page_transitions` | `PageTransitionPlan \| None` | `None` | — |
| `maintenance_previous_raw_content_by_page` | `Mapping[str, bytes] \| None` | `None` | — |
| `implementation_observations` | `Mapping[str, Any] \| None` | `None` | — |
| `extractor_registry` | `Mapping[str, str]` | `field(default_factory=dict)` | — |
| `plugin_extractor_components` | `Sequence[Mapping[str, Any]]` | `()` | — |
| `plugin_components` | `Sequence[Mapping[str, Any]]` | `()` | — |
| `plugin_lock_path` | `str \| None` | `None` | — |
| `plugin_lock_hash` | `str \| None` | `None` | — |
| `generation_options` | `Mapping[str, Any]` | `field(default_factory=dict)` | — |
| `generation_option_defaults` | `Mapping[str, Any]` | `field(default_factory=dict)` | — |
| `generation_option_allowlist` | `Sequence[str]` | `()` | — |
| `call_edges` | `Mapping[str, Any] \| Sequence[Mapping[str, Any]]` | `()` | — |
| `dependency_observations` | `Mapping[str, Any] \| Sequence[Mapping[str, Any]]` | `()` | — |
| `entrypoint_observations` | `Mapping[str, Any] \| Sequence[Mapping[str, Any]]` | `()` | — |
| `flows` | `Sequence[Mapping[str, Any]]` | `()` | — |
| `data_flows` | `Sequence[Mapping[str, Any]]` | `()` | — |
| `external_dependencies` | `Sequence[Mapping[str, Any]]` | `()` | — |
| `graph_analyzer_limitations` | `Mapping[str, Sequence[str]]` | `field(default_factory=dict)` | — |
| `graph_evidence_limit` | `int` | `20` | — |
| `governance` | `GovernanceLedger \| None` | `None` | — |
| `governance_moves` | `Mapping[str, str]` | `field(default_factory=dict)` | — |
| `committed_state` | `CommittedKnowledgeState \| None` | `field(default=None, repr=False, compare=False)` | — |
| `reuse_input_basis` | `Mapping[str, object] \| None` | `None` | — |
| `allow_maintenance_reuse_migration` | `bool` | `False` | — |
| `sync_analysis_commitment` | `Mapping[str, object] \| None` | `None` | — |
| `_plan_check` | `Callable[[KnowledgeCommitPlan, GovernanceLedger \| None], None] \| None` | `field(default=None, repr=False, compare=False)` | — |
| `_publication_check` | `Callable[[], None] \| None` | `field(default=None, repr=False, compare=False)` | — |
| `reuse_typed_graph` | `bool` | `False` | — |
| `knowledge_format` | `str \| None` | `None` | — |
| `planned_record_ids` | `dict[str, str] \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RuntimeKnowledgeInputs (src/llm_wiki_cli/services/knowledge_orchestration.py)"]
    n1["_finalize_bootstrap_artifacts (src/llm_wiki_cli/services/bootstrap_runtime.py)"]
    n2["_refresh_documentation_native_projection (src/llm_wiki_cli/services/documentation_native.py)"]
    n3["_commit_runtime_knowledge (src/llm_wiki_cli/services/knowledge_orchestration.py)"]
    n4["_prepared_runtime_governance (src/llm_wiki_cli/services/knowledge_orchestration.py)"]
    n5["_runtime_manifest_generation_inputs (src/llm_wiki_cli/services/knowledge_orchestration.py)"]
    n6["_stabilize_revision_only_noop (src/llm_wiki_cli/services/knowledge_orchestration.py)"]
    n7["build_runtime_knowledge_plan (src/llm_wiki_cli/services/knowledge_orchestration.py)"]
    n8["finalize_runtime_knowledge (src/llm_wiki_cli/services/knowledge_orchestration.py)"]
    n9["_migration_runtime_inputs (src/llm_wiki_cli/services/migrate_runtime.py)"]
    n10["_finalize_prepared_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/knowledge_orchestration.md"
    click n1 "../modules/bootstrap_runtime.md"
    click n2 "../modules/documentation_native.md"
    click n3 "../modules/knowledge_orchestration.md"
    click n4 "../modules/knowledge_orchestration.md"
    click n5 "../modules/knowledge_orchestration.md"
    click n6 "../modules/knowledge_orchestration.md"
    click n7 "../modules/knowledge_orchestration.md"
    click n8 "../modules/knowledge_orchestration.md"
    click n9 "../modules/migrate_runtime.md"
    click n10 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [knowledge_orchestration](../modules/knowledge_orchestration.md) | 0 | `_plan_check`, `_publication_check`, `allow_maintenance_reuse_migration`, `analysis_components`, `call_edges`, `committed_state`, `data_flows`, `dependency_observations`, `entity_occurrence_page_map`, `entrypoint_observations`, `external_dependencies`, `extractor_registry` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_finalize_bootstrap_artifacts` | call | [bootstrap_runtime](../modules/bootstrap_runtime.md) | 1 |
| `_refresh_documentation_native_projection` | call | [documentation_native](../modules/documentation_native.md) | 1 |
| `_commit_runtime_knowledge` | type_reference | [knowledge_orchestration](../modules/knowledge_orchestration.md) | — |
| `_prepared_runtime_governance` | type_reference | [knowledge_orchestration](../modules/knowledge_orchestration.md) | — |
| `_runtime_manifest_generation_inputs` | type_reference | [knowledge_orchestration](../modules/knowledge_orchestration.md) | — |
| `_stabilize_revision_only_noop` | type_reference | [knowledge_orchestration](../modules/knowledge_orchestration.md) | — |
| `build_runtime_knowledge_plan` | type_reference | [knowledge_orchestration](../modules/knowledge_orchestration.md) | — |
| `finalize_runtime_knowledge` | type_reference | [knowledge_orchestration](../modules/knowledge_orchestration.md) | — |
| `_migration_runtime_inputs` | call | [migrate_runtime](../modules/migrate_runtime.md) | 1 |
| `_migration_runtime_inputs` | type_reference | [migrate_runtime](../modules/migrate_runtime.md) | — |
| `_finalize_prepared_sync` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |

# _GuardInputs

**Location:** `src/llm_wiki_cli/services/sync_runtime.py:1902`
**Kind:** Class
**Bases:** —
**Module:** [sync_runtime](../modules/sync_runtime.md)

**Decorators:** `@dataclass(frozen=True, kw_only=True)`

## Description

The same observations apply when a normal sync can reuse its prior output.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `manifest` | `'SyncManifest'` | *required* | — |
| `source_snapshot` | `SourceSnapshot` | *required* | — |
| `application_diff` | `'SyncDiff'` | *required* | — |
| `surface_plan` | `_SurfaceInitializationPlan` | *required* | — |
| `infrastructure_plan` | `InfrastructureSyncPlan` | *required* | — |
| `source_selection_prune` | `SourceSelectionPruneResult` | *required* | — |
| `module_retirement_plan` | `module_retirement.ModuleRetirementPlan` | *required* | — |
| `committed_state` | `CommittedKnowledgeState` | *required* | — |
| `deselected_prose` | `module_retirement.DeselectedPageEvidence` | `module_retirement.DeselectedPageEvidence()` | — |
| `page_transitions` | `PageTransitionPlan \| None` | `None` | — |
| `seed_manifest` | `bool` | `False` | — |
| `repair_only` | `bool` | `False` | — |
| `generator_refresh_required` | `bool` | `False` | — |
| `runtime_basis_refresh` | `bool` | `False` | — |
| `generation_profile_changed` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_GuardInputs (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1["_PreparedSyncRun (src/llm_wiki_cli/services/sync_runtime.py)"]
    n2["_prepare_sync_run (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_sync_guard_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/sync_runtime.md"
    click n1 "../modules/sync_runtime.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_runtime](../modules/sync_runtime.md) | 0 | `application_diff`, `committed_state`, `deselected_prose`, `generation_profile_changed`, `generator_refresh_required`, `infrastructure_plan`, `manifest`, `module_retirement_plan`, `page_transitions`, `repair_only`, `runtime_basis_refresh`, `seed_manifest` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `_PreparedSyncRun` | [sync_runtime](../modules/sync_runtime.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_prepare_sync_run` | call | [sync_runtime](../modules/sync_runtime.md) | 2 |
| `_sync_guard_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |

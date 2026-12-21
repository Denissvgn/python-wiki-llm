# _PreparedSyncRun

**Location:** `src/llm_wiki_cli/services/sync_runtime.py:1931`
**Kind:** Class
**Bases:** `_GuardInputs`
**Module:** [sync_runtime](../modules/sync_runtime.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Immutable handoff from sync preparation to safety checks and application. It
keeps the validated manifest, live inventory and source snapshot, public and
application diffs, canonical page maps, optional-surface and infrastructure
plans, graph observations, and the flags that distinguish seeding, repair, or a
runtime-basis refresh. Keeping this state together prevents later steps from
recomputing against a different source tree.

`prior_generator_version` retains the version from the validated prior
projection so refusal and preview can explain a generator transition without
reloading authority. Missing provenance stays explicit. A version label is not
an artifact identity and does not refresh captured evidence.

`evidence_refresh_sources` records unchanged sources whose captured invalid
module/entity basis now normalizes successfully. It prevents the unchanged
knowledge shortcut, drives an apply-only refresh and preserves the distinction
between evidence repair and real source edits. Those inputs still count toward
ordinary broad-update review; the flag grants no force or recovery authority.

Carries a coherent full source/inventory plan and its page transitions through
application and publication. A scoped repair retains the original global inputs
inside its repair boundary while filtering only the evidence-refresh application
and recreating transitions for that subset. Global reconciliation is still
validated against the complete prior snapshot before publication.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `inventory_result` | `InventoryResult` | *required* | — |
| `inventory` | `dict` | *required* | — |
| `page_maps` | `_SyncPageMaps` | *required* | — |
| `diff` | `'SyncDiff'` | *required* | — |
| `repository_evidence` | `RepositoryEvidence` | *required* | — |
| `graph_observations` | `_RuntimeGraphObservations` | *required* | — |
| `runtime_provenance_changed` | `bool` | *required* | — |
| `log_missing` | `bool` | *required* | — |
| `guard_plan` | `SyncGuardPlan \| None` | `None` | — |
| `prior_generator_version` | `str \| None` | `None` | — |
| `evidence_refresh_sources` | `tuple[str, ...]` | `()` | — |
| `reuse_observations_hash` | `str \| None` | `None` | — |
| `entrypoint_analysis` | `_SyncEntryPointAnalysis \| None` | `None` | — |
| `contracts` | `dict \| None` | `None` | — |
| `analysis_reused` | `bool` | `False` | — |
| `analysis_input_key` | `dict \| None` | `None` | — |
| `transition_execution` | `PageTransitionExecution \| None` | `None` | — |
| `repair_boundary` | `ScopedRepairBoundary \| None` | `None` | — |
| `planned_record_ids` | `dict[str, str]` | `field(default_factory=dict, compare=False, repr=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_PreparedSyncRun (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1["_GuardInputs (src/llm_wiki_cli/services/sync_runtime.py)"]
    n2["_applied_sync_has_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_apply_prepared_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_enforce_sync_write_safety (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_finalize_prepared_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["_preflight_on_staged_copy (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["_prepare_sync_run (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["_print_dry_run_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_print_selection_prune_summary (src/llm_wiki_cli/services/sync_runtime.py)"]
    n10["_run_prepared_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n11["_run_sync_dry_run (src/llm_wiki_cli/services/sync_runtime.py)"]
    n12["_selection_pruning_has_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/sync_runtime.md"
    click n1 "../modules/sync_runtime.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/sync_runtime.md"
    click n10 "../modules/sync_runtime.md"
    click n11 "../modules/sync_runtime.md"
    click n12 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_runtime](../modules/sync_runtime.md) | 0 | `analysis_input_key`, `analysis_reused`, `contracts`, `diff`, `entrypoint_analysis`, `evidence_refresh_sources`, `graph_observations`, `guard_plan`, `inventory`, `inventory_result`, `log_missing`, `page_maps` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_GuardInputs` | [sync_runtime](../modules/sync_runtime.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_applied_sync_has_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_prepared_sync` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_enforce_sync_write_safety` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_finalize_prepared_sync` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_preflight_on_staged_copy` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_prepare_sync_run` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_prepare_sync_run` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_print_dry_run_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_print_selection_prune_summary` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_run_prepared_sync` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_run_sync_dry_run` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_selection_pruning_has_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.

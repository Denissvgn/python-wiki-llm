# _GuardRefusal

**Location:** `src/llm_wiki_cli/services/sync_runtime.py:289`
**Kind:** Class
**Bases:** `SyncAborted`
**Module:** [sync_runtime](../modules/sync_runtime.md)

## Description

The write was refused for reasons already present in the plan.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_GuardRefusal (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1["SyncAborted (src/llm_wiki_cli/services/sync_runtime.py)"]
    n2["_enforce_sync_write_safety (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_exit_if_large_unforced_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n0 --> n1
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
| [sync_runtime](../modules/sync_runtime.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `SyncAborted` | [sync_runtime](../modules/sync_runtime.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_enforce_sync_write_safety` | call | [sync_runtime](../modules/sync_runtime.md) | 2 |
| `_exit_if_large_unforced_diff` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |

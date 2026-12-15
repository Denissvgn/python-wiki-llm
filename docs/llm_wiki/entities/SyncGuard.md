# SyncGuard

**Location:** `src/llm_wiki_cli/services/sync_guards.py:16`
**Kind:** Class
**Bases:** —
**Module:** [sync_guards](../modules/sync_guards.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One measurement. Ratio thresholds are whole percentages of the prior count.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `dimension` | `str` | *required* | — |
| `guard` | `str` | *required* | — |
| `category` | `GuardCategory` | *required* | — |
| `numerator` | `int \| None` | *required* | — |
| `denominator` | `int \| None` | `None` | — |
| `threshold` | `int` | `0` | — |
| `applicable` | `bool` | `True` | — |
| `unknown` | `str \| None` | `None` | — |
| `next_action` | `str` | `'review-transition'` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `exceeds` | `(limit: int) -> bool` | — | — |
| `triggered` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncGuard (src/llm_wiki_cli/services/sync_guards.py)"]
    n1["size_guards (src/llm_wiki_cli/services/sync_guards.py)"]
    n2["SyncGuardPlan.failed (src/llm_wiki_cli/services/sync_guards.py)"]
    n3["SyncGuardPlan.reasons (src/llm_wiki_cli/services/sync_guards.py)"]
    n4["SyncGuardPlan.uncovered_reasons (src/llm_wiki_cli/services/sync_guards.py)"]
    n5["_exit_if_large_unforced_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["_failed_guard_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["_record_guard_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["_size_message (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_sync_guard_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/sync_guards.md"
    click n1 "../modules/sync_guards.md"
    click n2 "../modules/sync_guards.md"
    click n3 "../modules/sync_guards.md"
    click n4 "../modules/sync_guards.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_guards](../modules/sync_guards.md) | 2 | `applicable`, `category`, `denominator`, `dimension`, `guard`, `next_action`, `numerator`, `threshold`, `unknown` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `size_guards` | call | [sync_guards](../modules/sync_guards.md) | 2 |
| `size_guards` | type_reference | [sync_guards](../modules/sync_guards.md) | — |
| `SyncGuardPlan.failed` | call | [sync_guards](../modules/sync_guards.md) | 1 |
| `SyncGuardPlan.failed` | type_reference | [sync_guards](../modules/sync_guards.md) | — |
| `SyncGuardPlan.reasons` | type_reference | [sync_guards](../modules/sync_guards.md) | — |
| `SyncGuardPlan.uncovered_reasons` | type_reference | [sync_guards](../modules/sync_guards.md) | — |
| `_exit_if_large_unforced_diff` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_failed_guard_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_record_guard_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_size_message` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_sync_guard_plan` | call | [sync_runtime](../modules/sync_runtime.md) | 25 |
| `_sync_guard_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.

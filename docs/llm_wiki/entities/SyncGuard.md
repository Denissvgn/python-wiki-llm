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
    n1["_assess (src/llm_wiki_cli/services/large_draft_policy.py)"]
    n2["_known_measurements (src/llm_wiki_cli/services/large_draft_policy.py)"]
    n3["_output_guards (src/llm_wiki_cli/services/large_draft_policy.py)"]
    n4["_dry_run (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n5["_preview (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n6["size_guards (src/llm_wiki_cli/services/sync_guards.py)"]
    n7["SyncGuardPlan.failed (src/llm_wiki_cli/services/sync_guards.py)"]
    n8["SyncGuardPlan.reasons (src/llm_wiki_cli/services/sync_guards.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/sync_guards.md"
    click n1 "../modules/large_draft_policy.md"
    click n2 "../modules/large_draft_policy.md"
    click n3 "../modules/large_draft_policy.md"
    click n4 "../modules/large_draft_preview.md"
    click n5 "../modules/large_draft_preview.md"
    click n6 "../modules/sync_guards.md"
    click n7 "../modules/sync_guards.md"
    click n8 "../modules/sync_guards.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_guards](../modules/sync_guards.md) | 2 | `applicable`, `category`, `denominator`, `dimension`, `guard`, `next_action`, `numerator`, `threshold`, `unknown` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_assess` | type_reference | [large_draft_policy](../modules/large_draft_policy.md) | — |
| `_known_measurements` | type_reference | [large_draft_policy](../modules/large_draft_policy.md) | — |
| `_output_guards` | call | [large_draft_policy](../modules/large_draft_policy.md) | 2 |
| `_output_guards` | type_reference | [large_draft_policy](../modules/large_draft_policy.md) | — |
| `_dry_run` | call | [large_draft_preview](../modules/large_draft_preview.md) | 1 |
| `_dry_run` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `_preview` | call | [large_draft_preview](../modules/large_draft_preview.md) | 11 |
| `size_guards` | call | [sync_guards](../modules/sync_guards.md) | 2 |
| `size_guards` | type_reference | [sync_guards](../modules/sync_guards.md) | — |
| `SyncGuardPlan.failed` | call | [sync_guards](../modules/sync_guards.md) | 1 |
| `SyncGuardPlan.failed` | type_reference | [sync_guards](../modules/sync_guards.md) | — |
| `SyncGuardPlan.reasons` | type_reference | [sync_guards](../modules/sync_guards.md) | — |

> References: showing 12 of 22 logical references; 10 omitted by the 12-row generated summary limit.

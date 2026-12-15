# SyncGuardPlan

**Location:** `src/llm_wiki_cli/services/sync_guards.py:55`
**Kind:** Class
**Bases:** —
**Module:** [sync_guards](../modules/sync_guards.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

All evaluated guards, including inactive guards and the two surface counts.

The CLI can keep its historical manual approval path. Consumers considering
a numeric exception still need independent policy and candidate validation.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `checks` | `tuple[SyncGuard, ...]` | *required* | — |
| `surface_creations` | `int \| None` | `None` | — |
| `surface_removals` | `int \| None` | `None` | — |
| `unchanged` | `bool` | `False` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `reasons` | `() -> tuple[SyncGuard, ...]` | `@property` | — |
| `size_only` | `() -> bool` | `@property` | — |
| `requires_force` | `() -> bool` | `@property` | Whether the complete CLI preview includes actions needing manual force. |
| `uncovered_reasons` | `(size_limits: Mapping[str, int]) -> tuple[SyncGuard, ...]` | — | Compare reviewed numeric ceilings only. Never remove non-size reasons. |
| `disposition` | `(*, size_limits: Mapping[str, int] \| None = None) -> str` | — | A cleared size guard cannot certify policy, storage or a future output tree. |
| `failed` | `(category: GuardCategory, guard: str, unknown: str, action: str) -> SyncGuardPlan` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncGuardPlan (src/llm_wiki_cli/services/sync_guards.py)"]
    n1["SyncGuardPlan.failed (src/llm_wiki_cli/services/sync_guards.py)"]
    n2["_failed_guard_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_record_guard_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_sync_guard_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_unverified_owner (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["run_request (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["SyncError.__init__ (src/llm_wiki_cli/services/sync_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/sync_guards.md"
    click n1 "../modules/sync_guards.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_guards](../modules/sync_guards.md) | 6 | `checks`, `surface_creations`, `surface_removals`, `unchanged` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SyncGuardPlan.failed` | type_reference | [sync_guards](../modules/sync_guards.md) | — |
| `_failed_guard_plan` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_failed_guard_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_record_guard_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_sync_guard_plan` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_sync_guard_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_unverified_owner` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `run_request` | call | [sync_runtime](../modules/sync_runtime.md) | 2 |
| `SyncError.__init__` | type_reference | [sync_service](../modules/sync_service.md) | — |

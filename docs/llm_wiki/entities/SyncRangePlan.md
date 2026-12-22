# SyncRangePlan

**Location:** `src/llm_wiki_cli/services/sync_range.py:58`
**Kind:** Class
**Bases:** —
**Module:** [sync_range](../modules/sync_range.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Discovery obligations and actual preview changes stay independent.

Complete planning can still require review or protective holds. Fresh
maintenance identities are proposal-specific. No watermarks are advanced.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `requested_base` | `str` | *required* | — |
| `landed_sha` | `str` | *required* | — |
| `head_sha` | `str` | *required* | — |
| `branch` | `str \| None` | `None` | — |
| `guards` | `SyncGuardPlan` | `SyncGuardPlan(())` | — |
| `profile` | `str` | `''` | — |
| `fallbacks` | `tuple[str, ...]` | `()` | — |
| `inventory` | `frozenset[str]` | `frozenset()` | — |
| `pending` | `frozenset[str]` | `frozenset()` | — |
| `removed` | `frozenset[str]` | `frozenset()` | — |
| `affected` | `frozenset[str]` | `frozenset()` | — |
| `candidates` | `frozenset[str]` | `frozenset()` | — |
| `transitions` | `tuple[PageTransition, ...]` | `()` | — |
| `workflow_moves` | `tuple[tuple[str, str], ...]` | `()` | — |
| `obligations` | `tuple[ContentMismatch, ...]` | `()` | — |
| `incomplete_rules` | `tuple[str, ...]` | `()` | — |
| `pages` | `tuple[PageChange, ...]` | `()` | — |
| `storage` | `tuple[StorageInput, ...]` | `()` | — |
| `tombstones` | `frozenset[str]` | `frozenset()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `expanded` | `() -> bool` | `@property` | — |
| `complete` | `() -> bool` | `@property` | — |
| `blocked` | `(reason: str, action: str, *, category: GuardCategory = 'invalid') -> SyncRangePlan` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncRangePlan (src/llm_wiki_cli/services/sync_range.py)"]
    n1["_plan_captured_range (src/llm_wiki_cli/services/sync_range.py)"]
    n2["plan_sync_range (src/llm_wiki_cli/services/sync_range.py)"]
    n3["SyncRangePlan.blocked (src/llm_wiki_cli/services/sync_range.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/sync_range.md"
    click n1 "../modules/sync_range.md"
    click n2 "../modules/sync_range.md"
    click n3 "../modules/sync_range.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_range](../modules/sync_range.md) | 3 | `affected`, `branch`, `candidates`, `fallbacks`, `guards`, `head_sha`, `incomplete_rules`, `inventory`, `landed_sha`, `obligations`, `pages`, `pending` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_plan_captured_range` | type_reference | [sync_range](../modules/sync_range.md) | — |
| `plan_sync_range` | call | [sync_range](../modules/sync_range.md) | 1 |
| `plan_sync_range` | type_reference | [sync_range](../modules/sync_range.md) | — |
| `SyncRangePlan.blocked` | type_reference | [sync_range](../modules/sync_range.md) | — |

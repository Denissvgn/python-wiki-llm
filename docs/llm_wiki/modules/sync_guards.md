# sync_guards Module

**Path:** `src/llm_wiki_cli/services/sync_guards.py`

## Description

Sync planning evidence. A plan confers no authority to write or delete.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass`, `replace` |
| `typing` | `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/large_draft_policy.py"]
    n1["src/llm_wiki_cli/services/large_draft_preview.py"]
    n2["src/llm_wiki_cli/services/sync_guards.py"]
    n3["src/llm_wiki_cli/services/sync_range.py"]
    n4["src/llm_wiki_cli/services/sync_runtime.py"]
    n5["src/llm_wiki_cli/services/sync_service.py"]
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n1 --> n4
    n1 --> n5
    n3 --> n2
    n3 --> n4
    n4 --> n2
    n4 --> n5
    n5 --> n2
    click n0 "../modules/large_draft_policy.md"
    click n1 "../modules/large_draft_preview.md"
    click n2 "../modules/sync_guards.md"
    click n3 "../modules/sync_range.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [large_draft_policy](../modules/large_draft_policy.md) |
| Inbound | [large_draft_preview](../modules/large_draft_preview.md) |
| Inbound | [sync_range](../modules/sync_range.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [sync_service](../modules/sync_service.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [GuardCategory](../entities/GuardCategory.md) | Type alias | 10 | `Literal['size', 'protected', 'destructive', 'migration', 'policy', 'ownership', 'storage', 'invalid']` | — |
| [SyncGuard](../entities/SyncGuard.md) | Class | 16 | — | One measurement. Ratio thresholds are whole percentages of the prior count. |
| [SyncGuardPlan](../entities/SyncGuardPlan.md) | Class | 55 | — | All evaluated guards, including inactive guards and the two surface counts. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `size_guards` | `(dimension: str, affected: int, prior: int, *, maximum: int, ratio: float, minimum_prior: int, applicable: bool = True) -> tuple[SyncGuard, SyncGuard]` | — | Keep both observations even when the absolute limit alone would stop sync. |

# StorageInput

**Location:** `src/llm_wiki_cli/services/sync_range.py:51`
**Kind:** Class
**Bases:** —
**Module:** [sync_range](../modules/sync_range.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `StorageInput` in `src/llm_wiki_cli/services/sync_range.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `digest` | `str` | *required* | — |
| `needs_write` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["StorageInput (src/llm_wiki_cli/services/sync_range.py)"]
    n1["_storage (src/llm_wiki_cli/services/sync_range.py)"]
    n1 --> n0
    click n0 "../modules/sync_range.md"
    click n1 "../modules/sync_range.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_range](../modules/sync_range.md) | 0 | `digest`, `needs_write`, `path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_storage` | call | [sync_range](../modules/sync_range.md) | 1 |
| `_storage` | type_reference | [sync_range](../modules/sync_range.md) | — |

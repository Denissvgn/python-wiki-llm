# _StagedWrites

**Location:** `src/llm_wiki_engine/sync_recovery.py:335`
**Kind:** Class
**Bases:** —
**Module:** [sync_recovery](../modules/sync_recovery.md)

**Decorators:** `@dataclass`

## Description

Observe the writer's actual sequence without creating any recovery files.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `staged` | `Path` | *required* | — |
| `journal` | `NewPageJournal` | *required* | — |
| `images` | `dict[str, set[str \| None]]` | `field(default_factory=dict)` | — |
| `write_bytes` | `int` | `0` | — |
| `journal_bytes` | `int` | `0` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `before_write` | `(path: Path, content: bytes \| None) -> None` | — | — |
| `after_write` | `(path: Path, content: bytes \| None) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_StagedWrites (src/llm_wiki_engine/sync_recovery.py)"]
    n1["preflight_sync_pages (src/llm_wiki_engine/sync_recovery.py)"]
    n1 --> n0
    click n0 "../modules/sync_recovery.md"
    click n1 "../modules/sync_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_recovery](../modules/sync_recovery.md) | 2 | `images`, `journal`, `journal_bytes`, `staged`, `write_bytes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `preflight_sync_pages` | call | [sync_recovery](../modules/sync_recovery.md) | 1 |

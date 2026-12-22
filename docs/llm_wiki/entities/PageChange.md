# PageChange

**Location:** `src/llm_wiki_cli/services/sync_range.py:41`
**Kind:** Class
**Bases:** —
**Module:** [sync_range](../modules/sync_range.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Whole-page hashes and both sides of each changed section, including removals.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `before` | `str \| None` | *required* | — |
| `after` | `str \| None` | *required* | — |
| `sections` | `tuple[tuple[SectionObservation \| None, SectionObservation \| None], ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageChange (src/llm_wiki_cli/services/sync_range.py)"]
    n1["_pages (src/llm_wiki_cli/services/sync_range.py)"]
    n1 --> n0
    click n0 "../modules/sync_range.md"
    click n1 "../modules/sync_range.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_range](../modules/sync_range.md) | 0 | `after`, `before`, `path`, `sections` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_pages` | call | [sync_range](../modules/sync_range.md) | 1 |
| `_pages` | type_reference | [sync_range](../modules/sync_range.md) | — |

# GitRangeChange

**Location:** `src/llm_wiki_cli/services/change_selection.py:62`
**Kind:** Class
**Bases:** —
**Module:** [change_selection](../modules/change_selection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `GitRangeChange` in `src/llm_wiki_cli/services/change_selection.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `status` | `str` | *required* | — |
| `before` | `GitChangeSide \| None` | *required* | — |
| `after` | `GitChangeSide \| None` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitRangeChange (src/llm_wiki_cli/services/change_selection.py)"]
    n1["_parse_diff_changes (src/llm_wiki_cli/services/change_selection.py)"]
    n1 --> n0
    click n0 "../modules/change_selection.md"
    click n1 "../modules/change_selection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [change_selection](../modules/change_selection.md) | 0 | `after`, `before`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_parse_diff_changes` | call | [change_selection](../modules/change_selection.md) | 1 |
| `_parse_diff_changes` | type_reference | [change_selection](../modules/change_selection.md) | — |

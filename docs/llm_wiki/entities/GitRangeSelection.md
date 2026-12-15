# GitRangeSelection

**Location:** `src/llm_wiki_cli/services/change_selection.py:69`
**Kind:** Class
**Bases:** —
**Module:** [change_selection](../modules/change_selection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `GitRangeSelection` in `src/llm_wiki_cli/services/change_selection.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base_sha` | `str` | *required* | — |
| `head_sha` | `str` | *required* | — |
| `source_root` | `str` | *required* | — |
| `changes` | `tuple[GitRangeChange, ...]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `selection_boundary_changed` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitRangeSelection (src/llm_wiki_cli/services/change_selection.py)"]
    n1["select_diff_range (src/llm_wiki_cli/services/change_selection.py)"]
    n1 --> n0
    click n0 "../modules/change_selection.md"
    click n1 "../modules/change_selection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [change_selection](../modules/change_selection.md) | 1 | `base_sha`, `changes`, `head_sha`, `source_root` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `select_diff_range` | call | [change_selection](../modules/change_selection.md) | 1 |
| `select_diff_range` | type_reference | [change_selection](../modules/change_selection.md) | — |

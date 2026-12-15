# GitChangeSide

**Location:** `src/llm_wiki_cli/services/change_selection.py:51`
**Kind:** Class
**Bases:** —
**Module:** [change_selection](../modules/change_selection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One endpoint entry, with its exact Git and source-relative paths.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `source_path` | `str \| None` | *required* | — |
| `mode` | `str` | *required* | — |
| `object_id` | `str` | *required* | — |
| `selection_control` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitChangeSide (src/llm_wiki_cli/services/change_selection.py)"]
    n1["_change_side (src/llm_wiki_cli/services/change_selection.py)"]
    n1 --> n0
    click n0 "../modules/change_selection.md"
    click n1 "../modules/change_selection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [change_selection](../modules/change_selection.md) | 0 | `mode`, `object_id`, `path`, `selection_control`, `source_path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_change_side` | call | [change_selection](../modules/change_selection.md) | 1 |
| `_change_side` | type_reference | [change_selection](../modules/change_selection.md) | — |

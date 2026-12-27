# _RetiredEntry

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:305`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_RetiredEntry` in `src/llm_wiki_cli/services/drift_comparison.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `digest` | `str` | *required* | — |
| `edited` | `str \| None` | `None` | — |
| `table` | `int` | `0` | — |
| `line` | `int` | `-1` | — |
| `destination` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_RetiredEntry (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_comparison_entries (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_comparison_links (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 0 | `destination`, `digest`, `edited`, `line`, `table` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_entries` | call | [drift_comparison](../modules/drift_comparison.md) | 2 |
| `_comparison_entries` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_links` | call | [drift_comparison](../modules/drift_comparison.md) | 1 |
| `_comparison_links` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |

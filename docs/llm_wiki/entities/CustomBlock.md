# _CustomBlock

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:95`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_CustomBlock` in `src/llm_wiki_cli/services/drift_comparison.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `body` | `str` | *required* | — |
| `links` | `tuple[_RetiredEntry, ...]` | *required* | — |
| `intro` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_CustomBlock (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_comparison_entries (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_comparison_page (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["_set_own_sections_apart (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
    click n3 "../modules/drift_comparison.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 0 | `body`, `intro`, `links` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_entries` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_page` | call | [drift_comparison](../modules/drift_comparison.md) | 3 |
| `_set_own_sections_apart` | call | [drift_comparison](../modules/drift_comparison.md) | 1 |

# _ComparedSection

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:82`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_ComparedSection` in `src/llm_wiki_cli/services/drift_comparison.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `section` | `MarkdownSection` | *required* | — |
| `digest` | `str` | *required* | — |
| `cells` | `tuple[TableDescriptionCell, ...]` | `()` | — |
| `links` | `tuple[_RetiredEntry, ...]` | `()` | — |
| `unclear` | `frozenset[str]` | `frozenset()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_ComparedSection (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_comparison_entries (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_comparison_section (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["_index_row_differences (src/llm_wiki_cli/services/drift_comparison.py)"]
    n4["_row_delta (src/llm_wiki_cli/services/drift_comparison.py)"]
    n5["_set_own_sections_apart (src/llm_wiki_cli/services/drift_comparison.py)"]
    n6["_structure (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
    click n3 "../modules/drift_comparison.md"
    click n4 "../modules/drift_comparison.md"
    click n5 "../modules/drift_comparison.md"
    click n6 "../modules/drift_comparison.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 0 | `cells`, `digest`, `links`, `section`, `unclear` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_entries` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_section` | call | [drift_comparison](../modules/drift_comparison.md) | 2 |
| `_comparison_section` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_index_row_differences` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_row_delta` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_set_own_sections_apart` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_structure` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |

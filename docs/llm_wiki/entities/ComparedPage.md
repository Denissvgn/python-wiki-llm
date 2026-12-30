# _ComparedPage

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:135`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_ComparedPage` in `src/llm_wiki_cli/services/drift_comparison.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `header` | `str` | *required* | — |
| `sections` | `dict[str, list[_ComparedSection]]` | *required* | — |
| `custom` | `tuple[_CustomBlock, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_ComparedPage (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_comparison_page (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_comparison_retired (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["_described_rows (src/llm_wiki_cli/services/drift_comparison.py)"]
    n4["_dropped_descriptions (src/llm_wiki_cli/services/drift_comparison.py)"]
    n5["_rows_that_go (src/llm_wiki_cli/services/drift_comparison.py)"]
    n6["_set_own_sections_apart (src/llm_wiki_cli/services/drift_comparison.py)"]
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
| [drift_comparison](../modules/drift_comparison.md) | 0 | `custom`, `header`, `sections` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_page` | call | [drift_comparison](../modules/drift_comparison.md) | 1 |
| `_comparison_page` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_retired` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_described_rows` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_dropped_descriptions` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_rows_that_go` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_set_own_sections_apart` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |

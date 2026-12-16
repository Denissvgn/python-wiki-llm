# _ComparedSection

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:65`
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

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_ComparedSection (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_comparison_attribution (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_comparison_section (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 0 | `cells`, `digest`, `section` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_attribution` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_section` | call | [drift_comparison](../modules/drift_comparison.md) | 2 |
| `_comparison_section` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |

# _Description

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:118`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Where a page shows its docstring or an edited version of it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `page` | `DescribedPage` | *required* | — |
| `headings` | `frozenset[int]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `of` | `(page: DescribedPage, docstrings: Iterable[str]) -> _Description` | `@classmethod` | — |
| `generated` | `(markdown: str, docstring: str \| None) -> _Description \| None` | `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Description (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_comparison_page (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_Description.generated (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["_Description.of (src/llm_wiki_cli/services/drift_comparison.py)"]
    n4["Docstrings.divide (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
    click n3 "../modules/drift_comparison.md"
    click n4 "../modules/drift_comparison.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 2 | `headings`, `page` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_page` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_Description.generated` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_Description.of` | call | [drift_comparison](../modules/drift_comparison.md) | 1 |
| `_Description.of` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `Docstrings.divide` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |

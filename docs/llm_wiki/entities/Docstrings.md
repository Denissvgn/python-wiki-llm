# Docstrings

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:102`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What the Description of a source page can show, apart from hand-written text.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `expected` | `str \| None` | `None` | — |
| `previous` | `str \| None` | `None` | — |
| `recorded` | `tuple[str, ...]` | `()` | — |
| `semantics` | `Mapping[str, object] \| None` | `None` | — |
| `rows` | `WrittenTexts \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `divide` | `(markdown: str, starts: Mapping[str, str]) -> _Description \| None` | — | Divide a committed page at its Description, as a sync does. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Docstrings (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_dropped_descriptions (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["compare_page (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
    click n3 "../modules/drift_content.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 1 | `expected`, `previous`, `recorded`, `rows`, `semantics` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_dropped_descriptions` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `compare_page` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |

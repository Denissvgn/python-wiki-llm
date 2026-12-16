# _RowDelta

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:34`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_RowDelta` in `src/llm_wiki_cli/services/drift_comparison.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `missing` | `frozenset[str]` | *required* | — |
| `extra` | `frozenset[str]` | *required* | — |
| `observed` | `tuple[str, ...]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `reduces` | `(old: _RowDelta) -> bool` | — | Only additions of missing rows and removals of extra rows qualify. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_RowDelta (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_row_delta (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_RowDelta.reduces (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 1 | `extra`, `missing`, `observed` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_row_delta` | call | [drift_comparison](../modules/drift_comparison.md) | 1 |
| `_row_delta` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_RowDelta.reduces` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |

# _Effect

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:81`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Effect` in `src/llm_wiki_cli/services/drift_traversal.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `emitted` | `int` | *required* | — |
| `omitted` | `int` | *required* | — |
| `digest` | `bytes` | *required* | — |
| `issue` | `str` | `''` | — |
| `missing` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Effect (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["_index (src/llm_wiki_cli/services/drift_traversal.py)"]
    n2["_Totals.add (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
    click n2 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 0 | `digest`, `emitted`, `issue`, `missing`, `omitted` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_index` | call | [drift_traversal](../modules/drift_traversal.md) | 2 |
| `_Totals.add` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |

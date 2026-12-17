# _GraphBudget

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:134`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass`

## Description

Admit canonical JSON lines before retaining graph records or their digests.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `remaining` | `int` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `encode` | `(value) -> bytes` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_GraphBudget (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["_accepted_graph (src/llm_wiki_cli/services/drift_traversal.py)"]
    n2["_index (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
    click n2 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 1 | `remaining` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_accepted_graph` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `_accepted_graph` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `_index` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |

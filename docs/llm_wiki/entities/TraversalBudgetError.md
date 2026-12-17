# TraversalBudgetError

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:30`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [drift_traversal](../modules/drift_traversal.md)

## Description

The endpoint graph cannot fit a required traversal admission dimension.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TraversalBudgetError (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["ValueError"]
    n2["_accepted_graph (src/llm_wiki_cli/services/drift_traversal.py)"]
    n3["_GraphBudget.encode (src/llm_wiki_cli/services/drift_traversal.py)"]
    n4["_index (src/llm_wiki_cli/services/drift_traversal.py)"]
    n5["src/llm_wiki_cli/services/drift_view_projection.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_traversal.md"
    click n2 "../modules/drift_traversal.md"
    click n3 "../modules/drift_traversal.md"
    click n4 "../modules/drift_traversal.md"
    click n5 "../modules/drift_view_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_accepted_graph` | call | [drift_traversal](../modules/drift_traversal.md) | 2 |
| `_GraphBudget.encode` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `_index` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `drift_view_projection` | import | [drift_view_projection](../modules/drift_view_projection.md) | — |

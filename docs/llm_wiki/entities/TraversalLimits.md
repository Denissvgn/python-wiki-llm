# TraversalLimits

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:34`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Fixed upper bounds per index, per continuation and across all roots.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `declarations` | `int` | `100000` | — |
| `edges` | `int` | `250000` | — |
| `bytes` | `int` | `64 << 20` | — |
| `page` | `int` | `4096` | — |
| `work` | `int` | `10000000` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TraversalLimits (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["_accepted_graph (src/llm_wiki_cli/services/drift_traversal.py)"]
    n2["_index (src/llm_wiki_cli/services/drift_traversal.py)"]
    n3["build_flow_verifier (src/llm_wiki_cli/services/drift_traversal.py)"]
    n4["FlowVerifier.__init__ (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
    click n2 "../modules/drift_traversal.md"
    click n3 "../modules/drift_traversal.md"
    click n4 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 1 | `bytes`, `declarations`, `edges`, `page`, `work` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_accepted_graph` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `_index` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `build_flow_verifier` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `FlowVerifier.__init__` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |

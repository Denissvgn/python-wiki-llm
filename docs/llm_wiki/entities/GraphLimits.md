# GraphLimits

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:29`
**Kind:** Class
**Bases:** —
**Module:** [drift_reachability](../modules/drift_reachability.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Admission caps per endpoint, counting declarations and call occurrences.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `nodes` | `int` | `_MAX_NODES` | — |
| `edges` | `int` | `_MAX_EDGES` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GraphLimits (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1["_capture (src/llm_wiki_cli/services/drift_reachability.py)"]
    n2["discover_flow_impact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_reachability.md"
    click n2 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 1 | `edges`, `nodes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_capture` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `discover_flow_impact` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

# GraphLimits

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:37`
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
    n1["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n2["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n3["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n4["_capture (src/llm_wiki_cli/services/drift_reachability.py)"]
    n5["discover_flow_impact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_dependents.md"
    click n3 "../modules/drift_mapping.md"
    click n4 "../modules/drift_reachability.md"
    click n5 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 1 | `edges`, `nodes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `verify_generated_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `discover_dependents` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_capture` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `discover_flow_impact` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

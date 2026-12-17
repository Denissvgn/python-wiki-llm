# Dependents

**Location:** `src/llm_wiki_cli/services/drift_dependents.py:38`
**Kind:** Class
**Bases:** —
**Module:** [drift_dependents](../modules/drift_dependents.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Dependents` in `src/llm_wiki_cli/services/drift_dependents.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base` | `EndpointDependents` | *required* | — |
| `head` | `EndpointDependents` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n1["_endpoint (src/llm_wiki_cli/services/drift_dependents.py)"]
    n2["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_dependents.md"
    click n1 "../modules/drift_dependents.md"
    click n2 "../modules/drift_dependents.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dependents](../modules/drift_dependents.md) | 0 | `base`, `evidence`, `head` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_endpoint` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `discover_dependents` | call | [drift_dependents](../modules/drift_dependents.md) | 1 |
| `discover_dependents` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |

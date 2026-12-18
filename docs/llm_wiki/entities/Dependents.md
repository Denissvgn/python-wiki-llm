# Dependents

**Location:** `src/llm_wiki_cli/services/drift_dependents.py:39`
**Kind:** Class
**Bases:** —
**Module:** [drift_dependents](../modules/drift_dependents.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Keep what will be inspected apart from the graphs that can narrow it.

An unexplained gap in either graph selects every source and entry. Such a
gap can enlarge the scope but never hide a page from it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base` | `EndpointDependents` | *required* | — |
| `head` | `EndpointDependents` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |
| `scope` | `RuleFacts` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n1["_endpoint (src/llm_wiki_cli/services/drift_dependents.py)"]
    n2["_scope_evidence (src/llm_wiki_cli/services/drift_dependents.py)"]
    n3["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_dependents.md"
    click n1 "../modules/drift_dependents.md"
    click n2 "../modules/drift_dependents.md"
    click n3 "../modules/drift_dependents.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dependents](../modules/drift_dependents.md) | 0 | `base`, `evidence`, `head`, `scope` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_endpoint` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `_scope_evidence` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `discover_dependents` | call | [drift_dependents](../modules/drift_dependents.md) | 1 |
| `discover_dependents` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |

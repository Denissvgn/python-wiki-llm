# EndpointDependents

**Location:** `src/llm_wiki_cli/services/drift_dependents.py:30`
**Kind:** Class
**Bases:** —
**Module:** [drift_dependents](../modules/drift_dependents.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `EndpointDependents` in `src/llm_wiki_cli/services/drift_dependents.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `paths` | `frozenset[str]` | *required* | — |
| `flows` | `tuple[FlowRoot, ...]` | *required* | — |
| `entries` | `tuple[FlowRoot, ...]` | *required* | — |
| `uncertain_providers` | `frozenset[reach.Owner]` | `frozenset()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EndpointDependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n1["_endpoint (src/llm_wiki_cli/services/drift_dependents.py)"]
    n2["src/llm_wiki_cli/services/drift_mapping.py"]
    n3["_candidates (src/llm_wiki_cli/services/drift_views.py)"]
    n4["discover_views (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_dependents.md"
    click n1 "../modules/drift_dependents.md"
    click n2 "../modules/drift_mapping.md"
    click n3 "../modules/drift_views.md"
    click n4 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dependents](../modules/drift_dependents.md) | 0 | `entries`, `flows`, `paths`, `uncertain_providers` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_endpoint` | call | [drift_dependents](../modules/drift_dependents.md) | 2 |
| `_endpoint` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_candidates` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `discover_views` | type_reference | [drift_views](../modules/drift_views.md) | — |

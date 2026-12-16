# _Graph

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:87`
**Kind:** Class
**Bases:** —
**Module:** [drift_reachability](../modules/drift_reachability.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Graph` in `src/llm_wiki_cli/services/drift_reachability.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `DriftSource` | *required* | — |
| `records` | `dict[Owner, str \| None]` | `field(default_factory=dict)` | — |
| `ambiguous` | `set[Owner]` | `field(default_factory=set)` | — |
| `entries` | `tuple[FlowRoot, ...]` | `()` | — |
| `calls` | `tuple[CallSite, ...]` | `()` | — |
| `admitted` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Graph (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1["_capture (src/llm_wiki_cli/services/drift_reachability.py)"]
    n2["_impact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n3["_sites (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_reachability.md"
    click n2 "../modules/drift_reachability.md"
    click n3 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 0 | `admitted`, `ambiguous`, `calls`, `entries`, `records`, `source` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_capture` | call | [drift_reachability](../modules/drift_reachability.md) | 2 |
| `_capture` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_impact` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_sites` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

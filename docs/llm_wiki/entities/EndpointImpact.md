# EndpointImpact

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:62`
**Kind:** Class
**Bases:** —
**Module:** [drift_reachability](../modules/drift_reachability.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Inspect both sides of moves separately. Never join on bare names or slugs.

Conservative seeds include unchanged inventory records in changed files.
The inventory does not commit to entire callable bodies. Uncertain roots
may also have an independently established path to a seed.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `seeds` | `frozenset[Owner]` | *required* | — |
| `conservative` | `frozenset[Owner]` | *required* | — |
| `affected` | `frozenset[Owner]` | *required* | — |
| `roots` | `tuple[FlowRoot, ...]` | *required* | — |
| `uncertain_roots` | `tuple[FlowRoot, ...]` | *required* | — |
| `ambiguous_owners` | `frozenset[Owner]` | *required* | — |
| `calls` | `tuple[CallSite, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EndpointImpact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1["_impact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 0 | `affected`, `ambiguous_owners`, `calls`, `conservative`, `roots`, `seeds`, `uncertain_roots` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_impact` | call | [drift_reachability](../modules/drift_reachability.md) | 1 |
| `_impact` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

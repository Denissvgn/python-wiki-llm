# Dispatch

**Location:** `src/llm_wiki_cli/services/drift_dispatch.py:30`
**Kind:** Class
**Bases:** —
**Module:** [drift_dispatch](../modules/drift_dispatch.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `Dispatch` in `src/llm_wiki_cli/services/drift_dispatch.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `implementations` | `dict[Owner, int]` | `field(default_factory=dict)` | — |
| `properties` | `dict[Owner, tuple[int, ...]]` | `field(default_factory=dict)` | — |
| `accesses` | `dict[Declaration, tuple[Declaration, ...]]` | `field(default_factory=dict)` | — |
| `qualified` | `dict[Declaration, Owner]` | `field(default_factory=dict)` | — |
| `signatures` | `dict[Owner, tuple[int, ...]]` | `field(default_factory=dict)` | — |
| `callers` | `dict[Declaration, Owner]` | `field(default_factory=dict)` | — |
| `uncertain_owners` | `set[Owner]` | `field(default_factory=set)` | — |
| `uncertain_paths` | `set[str]` | `field(default_factory=set)` | — |
| `replaced_functions` | `set[Owner]` | `field(default_factory=set)` | — |
| `limits` | `set[str]` | `field(default_factory=set)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `uncertain` | `() -> set[str]` | `@property` | Summary for discovery only. Traversal uses the finer-grained sets. |
| `resolve` | `(edge: dict) -> Declaration \| None` | — | Accept only the resolver's full group for a single qualified target. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Dispatch (src/llm_wiki_cli/services/drift_dispatch.py)"]
    n1["build_dispatch (src/llm_wiki_cli/services/drift_dispatch.py)"]
    n2["_delegates (src/llm_wiki_cli/services/drift_reachability.py)"]
    n3["_qualified (src/llm_wiki_cli/services/drift_reachability.py)"]
    n4["_sites (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_dispatch.md"
    click n1 "../modules/drift_dispatch.md"
    click n2 "../modules/drift_reachability.md"
    click n3 "../modules/drift_reachability.md"
    click n4 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dispatch](../modules/drift_dispatch.md) | 2 | `accesses`, `callers`, `implementations`, `limits`, `properties`, `qualified`, `replaced_functions`, `signatures`, `uncertain_owners`, `uncertain_paths` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_dispatch` | call | [drift_dispatch](../modules/drift_dispatch.md) | 1 |
| `build_dispatch` | type_reference | [drift_dispatch](../modules/drift_dispatch.md) | — |
| `_delegates` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_qualified` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_sites` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

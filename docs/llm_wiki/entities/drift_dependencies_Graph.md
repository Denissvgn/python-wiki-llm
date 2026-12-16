# _Graph

**Location:** `src/llm_wiki_cli/services/drift_dependencies.py:139`
**Kind:** Class
**Bases:** —
**Module:** [drift_dependencies](../modules/drift_dependencies.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Graph` in `src/llm_wiki_cli/services/drift_dependencies.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `selected` | `set[str]` | *required* | — |
| `hard_gaps` | `set[str]` | `field(default_factory=set)` | — |
| `edges` | `dict[_Edge, set[str]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `origins` | `dict[_Edge, set[_Import]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `unsettled` | `dict[str, set[_Import]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `possible_targets` | `dict[str, set[str]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `unresolved` | `dict[_Unresolved, set[tuple]]` | `field(default_factory=lambda: defaultdict(set))` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `can_compare_edge` | `(edge: _Edge, other: _Graph) -> bool` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Graph (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n1["_edge_changes (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n2["_Graph.can_compare_edge (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n3["_resolve_graph (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_dependencies.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_dependencies.md"
    click n3 "../modules/drift_dependencies.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dependencies](../modules/drift_dependencies.md) | 1 | `edges`, `hard_gaps`, `origins`, `possible_targets`, `selected`, `unresolved`, `unsettled` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_edge_changes` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_Graph.can_compare_edge` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_resolve_graph` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `_resolve_graph` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |

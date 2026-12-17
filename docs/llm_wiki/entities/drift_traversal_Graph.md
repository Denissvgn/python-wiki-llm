# _Graph

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:120`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Graph` in `src/llm_wiki_cli/services/drift_traversal.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `keys` | `dict[Owner, _Declaration]` | *required* | — |
| `effects` | `dict[_Declaration, _Effect]` | *required* | — |
| `sites` | `dict[_Declaration, list[_Site]]` | *required* | — |
| `delegates` | `dict[_Declaration, list[_Declaration]]` | *required* | — |
| `uncertain` | `set[_Declaration]` | *required* | — |
| `gaps` | `dict[Owner, tuple[str, ...]]` | *required* | — |
| `binding` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Graph (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["_accepted_graph (src/llm_wiki_cli/services/drift_traversal.py)"]
    n2["_index (src/llm_wiki_cli/services/drift_traversal.py)"]
    n3["FlowVerifier.__init__ (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
    click n2 "../modules/drift_traversal.md"
    click n3 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 0 | `binding`, `delegates`, `effects`, `gaps`, `keys`, `sites`, `uncertain` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_accepted_graph` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `_index` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `_index` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `FlowVerifier.__init__` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |

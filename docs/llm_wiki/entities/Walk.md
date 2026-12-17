# _Walk

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:326`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Walk` in `src/llm_wiki_cli/services/drift_traversal.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `trace` | `str` | *required* | — |
| `root` | `_Declaration` | *required* | — |
| `scoped` | `EffectCoverage` | *required* | — |
| `pending` | `deque[tuple[list[_Site], int]]` | *required* | — |
| `seen` | `set[_Declaration]` | `field(default_factory=set)` | — |
| `totals` | `_Totals` | `field(default_factory=_Totals)` | — |
| `digest` | `hashlib._Hash` | `field(default_factory=hashlib.sha256)` | — |
| `emitted` | `int` | `0` | — |
| `external` | `int` | `0` | — |
| `unresolved` | `int` | `0` | — |
| `unverified` | `int` | `0` | — |
| `gaps` | `Counter[str]` | `field(default_factory=Counter)` | — |
| `cursor` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Walk (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["FlowVerifier._advance (src/llm_wiki_cli/services/drift_traversal.py)"]
    n2["FlowVerifier._begin (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
    click n2 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 0 | `cursor`, `digest`, `emitted`, `external`, `gaps`, `pending`, `root`, `scoped`, `seen`, `totals`, `trace`, `unresolved` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `FlowVerifier._advance` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `FlowVerifier._begin` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `FlowVerifier._begin` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |

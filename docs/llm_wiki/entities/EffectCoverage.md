# EffectCoverage

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:52`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `EffectCoverage` in `src/llm_wiki_cli/services/drift_traversal.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `observed` | `int \| None` | *required* | — |
| `emitted` | `int` | *required* | — |
| `reason` | `str \| None` | *required* | — |
| `missing` | `int` | *required* | — |
| `clipped` | `int` | *required* | — |
| `continuation` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EffectCoverage (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["_Totals.result (src/llm_wiki_cli/services/drift_traversal.py)"]
    n2["FlowVerifier._scope (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
    click n2 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 0 | `clipped`, `continuation`, `emitted`, `missing`, `observed`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Totals.result` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `_Totals.result` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `FlowVerifier._scope` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |

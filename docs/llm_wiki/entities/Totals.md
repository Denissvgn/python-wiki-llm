# _Totals

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:91`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Totals` in `src/llm_wiki_cli/services/drift_traversal.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `emitted` | `int` | `0` | — |
| `omitted` | `int` | `0` | — |
| `missing` | `int` | `0` | — |
| `issues` | `Counter[str]` | `field(default_factory=Counter)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `add` | `(item: _Effect)` | — | — |
| `result` | `(interruption: str = '') -> EffectCoverage` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Totals (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["FlowVerifier._scope (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 2 | `emitted`, `issues`, `missing`, `omitted` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `FlowVerifier._scope` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |

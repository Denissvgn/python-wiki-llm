# TraversalCoverage

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:61`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `TraversalCoverage` in `src/llm_wiki_cli/services/drift_traversal.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `observed` | `int \| None` | *required* | — |
| `emitted` | `int` | *required* | — |
| `reason` | `str \| None` | *required* | — |
| `external` | `int` | *required* | — |
| `unresolved` | `int` | *required* | — |
| `unverified` | `int` | *required* | — |
| `continuation` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TraversalCoverage (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["FlowVerifier._advance (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 0 | `continuation`, `emitted`, `external`, `observed`, `reason`, `unresolved`, `unverified` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `FlowVerifier._advance` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |

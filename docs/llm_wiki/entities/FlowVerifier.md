# FlowVerifier

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:342`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

## Description

One indexed endpoint. A continuation resumes only the active root walk.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(graph: _Graph, limits: TraversalLimits)` | — | — |
| `_scope` | `(flow: dict) -> EffectCoverage` | — | Inspect the original trace before any data-summary or diagram clipping. |
| `_begin` | `(flow: dict, trace: str) -> _Walk` | — | — |
| `_advance` | `(walk: _Walk, depth_truncated: bool, *, recheck: int = 0) -> FlowVerification` | — | — |
| `page` | `(flow: dict, continuation: str \| None = None) -> FlowVerification` | — | Resume the active walk only on an identical, unmodified trace. |
| `inspect` | `(flow: dict) -> FlowVerification` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FlowVerifier (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["build_flow_verifier (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_traversal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_flow_verifier` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `build_flow_verifier` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |

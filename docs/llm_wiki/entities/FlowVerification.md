# FlowVerification

**Location:** `src/llm_wiki_cli/services/drift_traversal.py:73`
**Kind:** Class
**Bases:** —
**Module:** [drift_traversal](../modules/drift_traversal.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `FlowVerification` in `src/llm_wiki_cli/services/drift_traversal.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `scoped` | `EffectCoverage` | *required* | — |
| `traversal` | `TraversalCoverage` | *required* | — |
| `reachable` | `EffectCoverage` | *required* | — |
| `digest` | `str` | *required* | — |
| `depth_truncated` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FlowVerification (src/llm_wiki_cli/services/drift_traversal.py)"]
    n1["src/llm_wiki_cli/services/drift_content.py"]
    n2["FlowVerifier._advance (src/llm_wiki_cli/services/drift_traversal.py)"]
    n3["FlowVerifier.inspect (src/llm_wiki_cli/services/drift_traversal.py)"]
    n4["FlowVerifier.page (src/llm_wiki_cli/services/drift_traversal.py)"]
    n5["_flow_analysis (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_traversal.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_traversal.md"
    click n3 "../modules/drift_traversal.md"
    click n4 "../modules/drift_traversal.md"
    click n5 "../modules/drift_view_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_traversal](../modules/drift_traversal.md) | 0 | `depth_truncated`, `digest`, `reachable`, `scoped`, `traversal` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_content` | import | [drift_content](../modules/drift_content.md) | — |
| `FlowVerifier._advance` | call | [drift_traversal](../modules/drift_traversal.md) | 1 |
| `FlowVerifier._advance` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `FlowVerifier.inspect` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `FlowVerifier.page` | type_reference | [drift_traversal](../modules/drift_traversal.md) | — |
| `_flow_analysis` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |

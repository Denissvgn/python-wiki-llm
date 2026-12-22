# FlowInspectionJob

**Location:** `src/llm_wiki_cli/services/flow_inspection.py:145`
**Kind:** Class
**Bases:** —
**Module:** [flow_inspection](../modules/flow_inspection.md)

## Description

One bounded index, one active walk. Starting any root discards its predecessor.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(capture: dict, *, receipt: object, profile: FlowInspectionProfile, limit: int)` | — | — |
| `_check_index_time` | `()` | — | — |
| `_charge` | `(walk: _InspectionWalk, kind: str) -> bool` | — | — |
| `_rows` | `(walk: _InspectionWalk) -> Iterator[dict]` | — | — |
| `_encoded` | `(walk: _InspectionWalk) -> Iterator[bytes]` | — | — |
| `page` | `(value: str, *, continuation: str \| None = None) -> dict[str, Any]` | — | Read the next page for an exact coordinate, using only this captured index. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FlowInspectionJob (src/llm_wiki_cli/services/flow_inspection.py)"]
    n1["src/llm_wiki_cli/services/documentation_queries.py"]
    n2["inspection_job (src/llm_wiki_cli/services/flow_followup.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/flow_inspection.md"
    click n1 "../modules/documentation_queries.md"
    click n2 "../modules/flow_followup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [flow_inspection](../modules/flow_inspection.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `documentation_queries` | import | [documentation_queries](../modules/documentation_queries.md) | — |
| `inspection_job` | call | [flow_followup](../modules/flow_followup.md) | 1 |

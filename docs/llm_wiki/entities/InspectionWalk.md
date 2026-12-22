# _InspectionWalk

**Location:** `src/llm_wiki_cli/services/flow_inspection.py:74`
**Kind:** Class
**Bases:** —
**Module:** [flow_inspection](../modules/flow_inspection.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_InspectionWalk` in `src/llm_wiki_cli/services/flow_inspection.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `root` | `_Owner` | *required* | — |
| `gaps` | `Counter[str]` | `field(default_factory=Counter)` | — |
| `digest` | `hashlib._Hash` | `field(default_factory=hashlib.sha256)` | — |
| `emitted` | `int` | `0` | — |
| `cursor` | `str \| None` | `None` | — |
| `pending` | `bytes \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_InspectionWalk (src/llm_wiki_cli/services/flow_inspection.py)"]
    n1["FlowInspectionJob._charge (src/llm_wiki_cli/services/flow_inspection.py)"]
    n2["FlowInspectionJob._encoded (src/llm_wiki_cli/services/flow_inspection.py)"]
    n3["FlowInspectionJob._rows (src/llm_wiki_cli/services/flow_inspection.py)"]
    n4["FlowInspectionJob.page (src/llm_wiki_cli/services/flow_inspection.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/flow_inspection.md"
    click n1 "../modules/flow_inspection.md"
    click n2 "../modules/flow_inspection.md"
    click n3 "../modules/flow_inspection.md"
    click n4 "../modules/flow_inspection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [flow_inspection](../modules/flow_inspection.md) | 0 | `cursor`, `digest`, `emitted`, `gaps`, `pending`, `root` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `FlowInspectionJob._charge` | type_reference | [flow_inspection](../modules/flow_inspection.md) | — |
| `FlowInspectionJob._encoded` | type_reference | [flow_inspection](../modules/flow_inspection.md) | — |
| `FlowInspectionJob._rows` | type_reference | [flow_inspection](../modules/flow_inspection.md) | — |
| `FlowInspectionJob.page` | call | [flow_inspection](../modules/flow_inspection.md) | 1 |

# SourceProjection

**Location:** `src/llm_wiki_cli/services/drift_projection.py:37`
**Kind:** Class
**Bases:** —
**Module:** [drift_projection](../modules/drift_projection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `SourceProjection` in `src/llm_wiki_cli/services/drift_projection.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `pages` | `Mapping[str, str]` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |
| `docstrings` | `Mapping[str, str]` | `field(default_factory=dict)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SourceProjection (src/llm_wiki_cli/services/drift_projection.py)"]
    n1["_source_projection (src/llm_wiki_cli/services/drift_projection.py)"]
    n2["project_inventory (src/llm_wiki_cli/services/drift_projection.py)"]
    n3["project_sources (src/llm_wiki_cli/services/drift_projection.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_projection.md"
    click n1 "../modules/drift_projection.md"
    click n2 "../modules/drift_projection.md"
    click n3 "../modules/drift_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_projection](../modules/drift_projection.md) | 0 | `docstrings`, `evidence`, `pages` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_source_projection` | call | [drift_projection](../modules/drift_projection.md) | 1 |
| `_source_projection` | type_reference | [drift_projection](../modules/drift_projection.md) | — |
| `project_inventory` | type_reference | [drift_projection](../modules/drift_projection.md) | — |
| `project_sources` | type_reference | [drift_projection](../modules/drift_projection.md) | — |

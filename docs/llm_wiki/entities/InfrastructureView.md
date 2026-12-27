# _InfrastructureView

**Location:** `src/llm_wiki_cli/services/drift_view_projection.py:397`
**Kind:** Class
**Bases:** —
**Module:** [drift_view_projection](../modules/drift_view_projection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_InfrastructureView` in `src/llm_wiki_cli/services/drift_view_projection.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `entries` | `list[dict]` | *required* | — |
| `owners` | `tuple[ViewPage, ...]` | *required* | — |
| `pages` | `dict[str, str]` | *required* | — |
| `departed` | `tuple[ViewPage, ...]` | *required* | — |
| `standing` | `frozenset[str]` | `frozenset()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_InfrastructureView (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n1["_view_infrastructure_entries (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n2["project_views (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_view_projection.md"
    click n1 "../modules/drift_view_projection.md"
    click n2 "../modules/drift_view_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_view_projection](../modules/drift_view_projection.md) | 0 | `departed`, `entries`, `owners`, `pages`, `standing` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_view_infrastructure_entries` | call | [drift_view_projection](../modules/drift_view_projection.md) | 2 |
| `_view_infrastructure_entries` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |
| `project_views` | call | [drift_view_projection](../modules/drift_view_projection.md) | 1 |

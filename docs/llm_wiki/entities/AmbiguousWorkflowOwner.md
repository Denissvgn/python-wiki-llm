# AmbiguousWorkflowOwner

**Location:** `src/llm_wiki_cli/services/extraction_service.py:3140`
**Kind:** Class
**Bases:** `SyncOwnershipError`
**Module:** [extraction_service](../modules/extraction_service.md)

## Description

Multiple workflow declarations have the same source and qualified symbol.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AmbiguousWorkflowOwner (src/llm_wiki_cli/services/extraction_service.py)"]
    n1["SyncOwnershipError (src/llm_wiki_engine/sync_ownership.py)"]
    n2["src/llm_wiki_cli/services/drift_view_projection.py"]
    n3["get_call_graph (src/llm_wiki_cli/services/extraction_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/extraction_service.md"
    click n1 "../modules/sync_ownership.md"
    click n2 "../modules/drift_view_projection.md"
    click n3 "../modules/extraction_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [extraction_service](../modules/extraction_service.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `SyncOwnershipError` | [sync_ownership](../modules/sync_ownership.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_view_projection` | import | [drift_view_projection](../modules/drift_view_projection.md) | — |
| `get_call_graph` | call | [extraction_service](../modules/extraction_service.md) | 1 |

# SyncOwnershipError

**Location:** `src/llm_wiki_engine/sync_ownership.py:6`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [sync_ownership](../modules/sync_ownership.md)

## Description

A page cannot be safely assigned to one recorded source entity.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncOwnershipError (src/llm_wiki_engine/sync_ownership.py)"]
    n1["ValueError"]
    n2["AmbiguousWorkflowOwner (src/llm_wiki_cli/services/extraction_service.py)"]
    n3["PageTransitionError (src/llm_wiki_engine/sync_ownership.py)"]
    n4["src/llm_wiki_cli/services/extraction_service.py"]
    n5["_ownership_error (src/llm_wiki_cli/services/sync_analysis.py)"]
    n6["_recorded_entity_pages (src/llm_wiki_cli/services/sync_analysis.py)"]
    n7["_prepare_sync_run (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["run_request (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["src/llm_wiki_cli/services/sync_transitions.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/sync_ownership.md"
    click n2 "../modules/extraction_service.md"
    click n3 "../modules/sync_ownership.md"
    click n4 "../modules/extraction_service.md"
    click n5 "../modules/sync_analysis.md"
    click n6 "../modules/sync_analysis.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/sync_transitions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_ownership](../modules/sync_ownership.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |
| Subclass | `AmbiguousWorkflowOwner` | [extraction_service](../modules/extraction_service.md) |
| Subclass | `PageTransitionError` | [sync_ownership](../modules/sync_ownership.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `extraction_service` | import | [extraction_service](../modules/extraction_service.md) | — |
| `_ownership_error` | call | [sync_analysis](../modules/sync_analysis.md) | 1 |
| `_ownership_error` | type_reference | [sync_analysis](../modules/sync_analysis.md) | — |
| `_recorded_entity_pages` | call | [sync_analysis](../modules/sync_analysis.md) | 2 |
| `_prepare_sync_run` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `run_request` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `sync_transitions` | import | [sync_transitions](../modules/sync_transitions.md) | — |

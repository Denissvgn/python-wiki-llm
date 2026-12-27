# sync_ownership Module

**Path:** `src/llm_wiki_engine/sync_ownership.py`

## Description

Errors raised when a sync cannot keep verified page ownership.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/extraction_service.py"]
    n1["src/llm_wiki_cli/services/governed_names.py"]
    n2["src/llm_wiki_cli/services/sync_analysis.py"]
    n3["src/llm_wiki_cli/services/sync_transitions.py"]
    n4["src/llm_wiki_engine/sync_ownership.py"]
    n5["src/llm_wiki_engine/sync_transition_execution.py"]
    n0 --> n4
    n1 --> n3
    n1 --> n4
    n2 --> n4
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n5 --> n4
    click n0 "../modules/extraction_service.md"
    click n1 "../modules/governed_names.md"
    click n2 "../modules/sync_analysis.md"
    click n3 "../modules/sync_transitions.md"
    click n4 "../modules/sync_ownership.md"
    click n5 "../modules/sync_transition_execution.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [extraction_service](../modules/extraction_service.md) |
| Inbound | [governed_names](../modules/governed_names.md) |
| Inbound | [sync_analysis](../modules/sync_analysis.md) |
| Inbound | [sync_transitions](../modules/sync_transitions.md) |
| Inbound | [sync_transition_execution](../modules/sync_transition_execution.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SyncOwnershipError](../entities/SyncOwnershipError.md) | 6 | `ValueError` | A page cannot be safely assigned to one recorded source entity. |
| [PageTransitionError](../entities/PageTransitionError.md) | 10 | `SyncOwnershipError` | The intended page writes cannot preserve verified ownership. |

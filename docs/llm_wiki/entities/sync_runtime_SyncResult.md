# SyncResult

**Location:** `src/llm_wiki_cli/services/sync_runtime.py:681`
**Kind:** Class
**Bases:** —
**Module:** [sync_runtime](../modules/sync_runtime.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `SyncResult` in `src/llm_wiki_cli/services/sync_runtime.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `created` | `int` | `0` | — |
| `updated` | `int` | `0` | — |
| `metadata_only` | `int` | `0` | — |
| `skipped` | `int` | `0` | — |
| `deprecated` | `int` | `0` | — |
| `preserved_semantic` | `int` | `0` | — |
| `retired_module_paths` | `list[str]` | `field(default_factory=list)` | — |
| `rendered_module_hashes` | `dict[str, str]` | `field(default_factory=dict)` | — |
| `regenerated_evidence_page_paths` | `set[str]` | `field(default_factory=set)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncResult (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1["_append_log (src/llm_wiki_cli/services/sync_runtime.py)"]
    n2["_applied_sync_has_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_apply_current_infrastructure_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_apply_deselected_infrastructure_pages (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_apply_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["_apply_entity_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["_apply_infrastructure_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["_apply_module_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_apply_prepared_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n10["_apply_refreshed_file_pages (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/sync_runtime.md"
    click n1 "../modules/sync_runtime.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/sync_runtime.md"
    click n10 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_runtime](../modules/sync_runtime.md) | 0 | `created`, `deprecated`, `metadata_only`, `preserved_semantic`, `regenerated_evidence_page_paths`, `rendered_module_hashes`, `retired_module_paths`, `skipped`, `updated` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_append_log` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_applied_sync_has_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_current_infrastructure_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_deselected_infrastructure_pages` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_diff` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_apply_diff` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_entity_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_infrastructure_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_module_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_prepared_sync` | call | [sync_runtime](../modules/sync_runtime.md) | 4 |
| `_apply_prepared_sync` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_refreshed_file_pages` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |

> References: showing 12 of 39 logical references; 27 omitted by the 12-row generated summary limit.

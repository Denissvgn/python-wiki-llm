# SyncDiff

**Location:** `src/llm_wiki_cli/services/sync_analysis.py:135`
**Kind:** Class
**Bases:** —
**Module:** [sync_analysis](../modules/sync_analysis.md)

**Decorators:** `@dataclass`

## Description

Categorised difference between a persisted manifest and live inventory.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `new_files` | `list[str]` | `field(default_factory=list)` | — |
| `changed_files` | `list[str]` | `field(default_factory=list)` | — |
| `metadata_only_files` | `list[str]` | `field(default_factory=list)` | — |
| `unchanged_files` | `list[str]` | `field(default_factory=list)` | — |
| `removed_files` | `list[str]` | `field(default_factory=list)` | — |
| `moved_entities` | `dict[str, tuple[str, str]]` | `field(default_factory=dict)` | — |
| `renamed_entity_pages` | `dict[tuple[str, str], tuple[str, str]]` | `field(default_factory=dict)` | — |
| `renamed_module_pages` | `dict[str, tuple[str, str]]` | `field(default_factory=dict)` | — |
| `renamed_entity_occurrences` | `dict[tuple[str, str, int], tuple[str, str]]` | `field(default_factory=dict)` | — |
| `missing_pages` | `dict[str, ManifestPageSource]` | `field(default_factory=dict)` | — |
| `generated_page_repairs` | `dict[str, ManifestPageSource]` | `field(default_factory=dict)` | — |
| `module_retirements` | `dict[str, tuple[str, str]]` | `field(default_factory=dict)` | — |
| `retirement_repairs` | `bool` | `False` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `entity_page_renames` | `() -> dict[tuple[str, str, int], tuple[str, str]]` | `@property` | — |
| `affected_sources` | `() -> frozenset[str]` | `@property` | The breadth guard counts input paths, including both ends of a move. |
| `has_changes` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncDiff (src/llm_wiki_cli/services/sync_analysis.py)"]
    n1["compute_sync_diff (src/llm_wiki_cli/services/sync_analysis.py)"]
    n2["_affected_source_files (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_append_log (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_apply_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_apply_entity_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["_apply_module_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["_apply_refreshed_file_pages (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["_apply_sync_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_build_apply_diff_context (src/llm_wiki_cli/services/sync_runtime.py)"]
    n10["_compute_sync_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n11["_deprecate_removed_files (src/llm_wiki_cli/services/sync_runtime.py)"]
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
    n11 --> n0
    click n0 "../modules/sync_analysis.md"
    click n1 "../modules/sync_analysis.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/sync_runtime.md"
    click n10 "../modules/sync_runtime.md"
    click n11 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_analysis](../modules/sync_analysis.md) | 3 | `changed_files`, `generated_page_repairs`, `metadata_only_files`, `missing_pages`, `module_retirements`, `moved_entities`, `new_files`, `removed_files`, `renamed_entity_occurrences`, `renamed_entity_pages`, `renamed_module_pages`, `retirement_repairs` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `compute_sync_diff` | call | [sync_analysis](../modules/sync_analysis.md) | 1 |
| `compute_sync_diff` | type_reference | [sync_analysis](../modules/sync_analysis.md) | — |
| `_affected_source_files` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_append_log` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_diff` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_entity_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_module_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_refreshed_file_pages` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_sync_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_build_apply_diff_context` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_compute_sync_diff` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_deprecate_removed_files` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |

> References: showing 12 of 30 logical references; 18 omitted by the 12-row generated summary limit.

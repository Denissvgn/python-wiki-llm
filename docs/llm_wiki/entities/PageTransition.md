# PageTransition

**Location:** `src/llm_wiki_cli/services/sync_transitions.py:30`
**Kind:** Class
**Bases:** —
**Module:** [sync_transitions](../modules/sync_transitions.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `PageTransition` in `src/llm_wiki_cli/services/sync_transitions.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `owner` | `ManifestPageSource` | *required* | — |
| `previous_owner` | `ManifestPageSource \| None` | *required* | — |
| `old_path` | `str \| None` | *required* | — |
| `source_path` | `str \| None` | *required* | — |
| `final_path` | `str` | *required* | — |
| `refresh_requested` | `bool` | *required* | — |
| `revival_body_hash` | `str \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `action` | `() -> str` | `@property` | — |
| `source_missing` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageTransition (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1["src/llm_wiki_cli/services/drift_projection.py"]
    n2["src/llm_wiki_cli/services/sync_range.py"]
    n3["_apply_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_apply_sync_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_deprecate_existing_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["_governance_moves_for_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["_plan_source_page_transitions (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["_preflight_page_transition_governance (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_rows_of_returned_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n10["_retained_page_repairs (src/llm_wiki_cli/services/sync_transitions.py)"]
    n11["plan_page_transitions (src/llm_wiki_cli/services/sync_transitions.py)"]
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
    click n0 "../modules/sync_transitions.md"
    click n1 "../modules/drift_projection.md"
    click n2 "../modules/sync_range.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/sync_runtime.md"
    click n10 "../modules/sync_transitions.md"
    click n11 "../modules/sync_transitions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_transitions](../modules/sync_transitions.md) | 2 | `final_path`, `old_path`, `owner`, `previous_owner`, `refresh_requested`, `revival_body_hash`, `source_path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_projection` | import | [drift_projection](../modules/drift_projection.md) | — |
| `sync_range` | import | [sync_range](../modules/sync_range.md) | — |
| `_apply_diff` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_sync_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_deprecate_existing_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_governance_moves_for_sync` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_plan_source_page_transitions` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_preflight_page_transition_governance` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_rows_of_returned_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_retained_page_repairs` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |
| `plan_page_transitions` | call | [sync_transitions](../modules/sync_transitions.md) | 1 |
| `plan_page_transitions` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |

# PageTransition

**Location:** `src/llm_wiki_cli/services/sync_transitions.py:26`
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
    n3["_retained_page_repairs (src/llm_wiki_cli/services/sync_transitions.py)"]
    n4["plan_page_transitions (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/sync_transitions.md"
    click n1 "../modules/drift_projection.md"
    click n2 "../modules/sync_range.md"
    click n3 "../modules/sync_transitions.md"
    click n4 "../modules/sync_transitions.md"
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
| `_retained_page_repairs` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |
| `plan_page_transitions` | call | [sync_transitions](../modules/sync_transitions.md) | 1 |
| `plan_page_transitions` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |

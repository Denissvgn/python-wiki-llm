# GitRangeSelection

**Location:** `src/llm_wiki_cli/services/change_selection.py:69`
**Kind:** Class
**Bases:** —
**Module:** [change_selection](../modules/change_selection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `GitRangeSelection` in `src/llm_wiki_cli/services/change_selection.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base_sha` | `str` | *required* | — |
| `head_sha` | `str` | *required* | — |
| `source_root` | `str` | *required* | — |
| `changes` | `tuple[GitRangeChange, ...]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `selection_boundary_changed` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitRangeSelection (src/llm_wiki_cli/services/change_selection.py)"]
    n1["select_diff_range (src/llm_wiki_cli/services/change_selection.py)"]
    n2["check_sync (src/llm_wiki_cli/services/drift_check.py)"]
    n3["_capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n4["open_drift_snapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n5["preview_large_draft (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/change_selection.md"
    click n1 "../modules/change_selection.md"
    click n2 "../modules/drift_check.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/drift_snapshots.md"
    click n5 "../modules/large_draft_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [change_selection](../modules/change_selection.md) | 1 | `base_sha`, `changes`, `head_sha`, `source_root` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `select_diff_range` | call | [change_selection](../modules/change_selection.md) | 1 |
| `select_diff_range` | type_reference | [change_selection](../modules/change_selection.md) | — |
| `check_sync` | call | [drift_check](../modules/drift_check.md) | 1 |
| `_capture` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `open_drift_snapshots` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `preview_large_draft` | call | [large_draft_preview](../modules/large_draft_preview.md) | 1 |

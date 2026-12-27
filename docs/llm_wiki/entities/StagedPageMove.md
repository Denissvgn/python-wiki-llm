# StagedPageMove

**Location:** `src/llm_wiki_cli/services/sync_transitions.py:55`
**Kind:** Class
**Bases:** —
**Module:** [sync_transitions](../modules/sync_transitions.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `StagedPageMove` in `src/llm_wiki_cli/services/sync_transitions.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source_path` | `str` | *required* | — |
| `staging_slot` | `str` | *required* | — |
| `final_path` | `str` | *required* | — |
| `retained` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["StagedPageMove (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1["plan_page_transitions (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1 --> n0
    click n0 "../modules/sync_transitions.md"
    click n1 "../modules/sync_transitions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_transitions](../modules/sync_transitions.md) | 0 | `final_path`, `retained`, `source_path`, `staging_slot` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `plan_page_transitions` | call | [sync_transitions](../modules/sync_transitions.md) | 2 |

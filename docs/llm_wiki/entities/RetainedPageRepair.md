# RetainedPageRepair

**Location:** `src/llm_wiki_cli/services/sync_transitions.py:63`
**Kind:** Class
**Bases:** —
**Module:** [sync_transitions](../modules/sync_transitions.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `RetainedPageRepair` in `src/llm_wiki_cli/services/sync_transitions.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `expected_bytes` | `bytes` | *required* | — |
| `text` | `str` | *required* | — |
| `staging_slot` | `str` | *required* | — |
| `reason` | `str` | `'links'` | — |
| `final_path` | `str \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `target` | `() -> str` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RetainedPageRepair (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1["plan_generated_source_repairs (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n2["_plan_source_page_transitions (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_retained_page_repairs (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/sync_transitions.md"
    click n1 "../modules/sync_generated_sections.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_transitions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_transitions](../modules/sync_transitions.md) | 1 | `expected_bytes`, `final_path`, `path`, `reason`, `staging_slot`, `text` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `plan_generated_source_repairs` | call | [sync_generated_sections](../modules/sync_generated_sections.md) | 1 |
| `_plan_source_page_transitions` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_retained_page_repairs` | call | [sync_transitions](../modules/sync_transitions.md) | 1 |
| `_retained_page_repairs` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |

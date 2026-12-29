# Combined

**Location:** `src/llm_wiki_cli/services/merge_conflicts.py:45`
**Kind:** Class
**Bases:** —
**Module:** [merge_conflicts](../modules/merge_conflicts.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Combined` in `src/llm_wiki_cli/services/merge_conflicts.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `text` | `str` | *required* | — |
| `undecided` | `tuple[str, ...]` | `()` | — |
| `lost` | `tuple[tuple[Key, int], ...]` | `()` | — |
| `writers` | `Mapping[Key, int \| None]` | `field(default_factory=dict)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Combined (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n1["_Choice.result (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n2["combine_described (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n3["combine_index (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n4["combine_section (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n5["combine_whole (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n6["Losses.follow (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n7["_Decisions._combined (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n8["combine_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/merge_conflicts.md"
    click n1 "../modules/merge_conflicts.md"
    click n2 "../modules/merge_conflicts.md"
    click n3 "../modules/merge_conflicts.md"
    click n4 "../modules/merge_conflicts.md"
    click n5 "../modules/merge_conflicts.md"
    click n6 "../modules/merge_conflicts.md"
    click n7 "../modules/unrecorded_pages.md"
    click n8 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_conflicts](../modules/merge_conflicts.md) | 0 | `lost`, `text`, `undecided`, `writers` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Choice.result` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |
| `_Choice.result` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_described` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_index` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_section` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |
| `combine_section` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_whole` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `Losses.follow` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `_Decisions._combined` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 2 |
| `_Decisions._combined` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `combine_file` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `combine_file` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

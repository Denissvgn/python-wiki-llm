# Versions

**Location:** `src/llm_wiki_cli/services/merge_conflicts.py:32`
**Kind:** Class
**Bases:** —
**Module:** [merge_conflicts](../modules/merge_conflicts.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A file as each branch has it, and as it was before if that is known.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `ours` | `str` | *required* | — |
| `theirs` | `str` | *required* | — |
| `base` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Versions (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n1["combine_described (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n2["combine_index (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n3["combine_log (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n4["combine_section (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n5["combine_whole (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n6["versions (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n7["_lines (src/llm_wiki_cli/services/merged_pages.py)"]
    n8["Page.texts (src/llm_wiki_cli/services/merged_pages.py)"]
    n9["MergedSurfaces._bring_texts (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n10["_Decisions._combined (src/llm_wiki_cli/services/unrecorded_pages.py)"]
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
    click n0 "../modules/merge_conflicts.md"
    click n1 "../modules/merge_conflicts.md"
    click n2 "../modules/merge_conflicts.md"
    click n3 "../modules/merge_conflicts.md"
    click n4 "../modules/merge_conflicts.md"
    click n5 "../modules/merge_conflicts.md"
    click n6 "../modules/merge_conflicts.md"
    click n7 "../modules/merged_pages.md"
    click n8 "../modules/merged_pages.md"
    click n9 "../modules/merged_surfaces.md"
    click n10 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_conflicts](../modules/merge_conflicts.md) | 0 | `base`, `ours`, `theirs` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `combine_described` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_index` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_log` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_section` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_whole` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `versions` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |
| `versions` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `_lines` | call | [merged_pages](../modules/merged_pages.md) | 1 |
| `Page.texts` | call | [merged_pages](../modules/merged_pages.md) | 1 |
| `Page.texts` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `MergedSurfaces._bring_texts` | call | [merged_surfaces](../modules/merged_surfaces.md) | 1 |
| `_Decisions._combined` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |

> References: showing 12 of 20 logical references; 8 omitted by the 12-row generated summary limit.

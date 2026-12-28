# Dropped

**Location:** `src/llm_wiki_cli/services/merged_pages.py:51`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Texts that are not in the wiki any more, because somebody has chosen another version.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `parts` | `tuple[str, ...]` | *required* | — |
| `commit` | `str` | *required* | — |
| `page` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Dropped (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement._settle (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["_Decisions._combined (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n3["_lay_out_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n4["_lay_out_ledger (src/llm_wiki_cli/services/wiki_merge.py)"]
    n5["_lay_out_other_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n6["_merged_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n7["_name_lost_edits (src/llm_wiki_cli/services/wiki_merge.py)"]
    n8["_name_unreadable_pages (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/merged_pages.md"
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/unrecorded_pages.md"
    click n3 "../modules/wiki_merge.md"
    click n4 "../modules/wiki_merge.md"
    click n5 "../modules/wiki_merge.md"
    click n6 "../modules/wiki_merge.md"
    click n7 "../modules/wiki_merge.md"
    click n8 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 0 | `commit`, `page`, `parts`, `path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement._settle` | call | [merged_pages](../modules/merged_pages.md) | 1 |
| `_Decisions._combined` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `_Decisions._combined` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_lay_out_files` | call | [wiki_merge](../modules/wiki_merge.md) | 2 |
| `_lay_out_ledger` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_lay_out_other_files` | call | [wiki_merge](../modules/wiki_merge.md) | 2 |
| `_merged_file` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_name_lost_edits` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_name_unreadable_pages` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |

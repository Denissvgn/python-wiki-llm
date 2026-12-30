# Dropped

**Location:** `src/llm_wiki_cli/services/merged_pages.py:81`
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
| `source` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Dropped (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement._name_missing_texts (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["_Placement.run (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["_page_of_function (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n4["MergedSurfaces._collect_texts (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n5["_Decisions._combined (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n6["_lay_out_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n7["_lay_out_ledger (src/llm_wiki_cli/services/wiki_merge.py)"]
    n8["_lay_out_other_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n9["_merged_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n10["_name_lost_edits (src/llm_wiki_cli/services/wiki_merge.py)"]
    n11["_name_unreadable_pages (src/llm_wiki_cli/services/wiki_merge.py)"]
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
    click n0 "../modules/merged_pages.md"
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/merged_surfaces.md"
    click n4 "../modules/merged_surfaces.md"
    click n5 "../modules/unrecorded_pages.md"
    click n6 "../modules/wiki_merge.md"
    click n7 "../modules/wiki_merge.md"
    click n8 "../modules/wiki_merge.md"
    click n9 "../modules/wiki_merge.md"
    click n10 "../modules/wiki_merge.md"
    click n11 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 0 | `commit`, `page`, `parts`, `path`, `source` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement._name_missing_texts` | call | [merged_pages](../modules/merged_pages.md) | 1 |
| `_Placement.run` | call | [merged_pages](../modules/merged_pages.md) | 1 |
| `_page_of_function` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `MergedSurfaces._collect_texts` | call | [merged_surfaces](../modules/merged_surfaces.md) | 1 |
| `_Decisions._combined` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `_Decisions._combined` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_lay_out_files` | call | [wiki_merge](../modules/wiki_merge.md) | 4 |
| `_lay_out_ledger` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_lay_out_other_files` | call | [wiki_merge](../modules/wiki_merge.md) | 2 |
| `_merged_file` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_name_lost_edits` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_name_unreadable_pages` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.

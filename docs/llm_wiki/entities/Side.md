# Side

**Location:** `src/llm_wiki_cli/services/merged_pages.py:251`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

## Description

The pages of one side.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(commits: WikiCommits, branch: Branch, number: int, source: Source \| None = None)` | — | — |
| `has_page_of_person` | `(path: str) -> bool` | — | Whether a person has created a page where a sync puts those of classes and modules, or has replaced all text of a former one. |
| `version` | `(path: str) -> Version \| None` | — | Return the page of a class or module that this side has recorded with this name. |
| `name_before` | `(path: str, base: str) -> str \| None` | — | Return the name that a page had in an earlier commit, unless it is new. |
| `version_since` | `(name: str, base: str) -> Version \| None` | — | Return what has become of a page of an earlier commit. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Side (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["lay_out_pages (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["Sides.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n4["Sides._before (src/llm_wiki_cli/services/merged_pages.py)"]
    n5["Sides.in_order (src/llm_wiki_cli/services/merged_pages.py)"]
    n6["Sides.is_asked (src/llm_wiki_cli/services/merged_pages.py)"]
    n7["Sides.is_dropped (src/llm_wiki_cli/services/merged_pages.py)"]
    n8["_lay_out_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n9["_lay_out_ledger (src/llm_wiki_cli/services/wiki_merge.py)"]
    n10["_lay_out_other_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n11["_merged_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n12["_name_lost_edits (src/llm_wiki_cli/services/wiki_merge.py)"]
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
    n12 --> n0
    click n0 "../modules/merged_pages.md"
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/merged_pages.md"
    click n4 "../modules/merged_pages.md"
    click n5 "../modules/merged_pages.md"
    click n6 "../modules/merged_pages.md"
    click n7 "../modules/merged_pages.md"
    click n8 "../modules/wiki_merge.md"
    click n9 "../modules/wiki_merge.md"
    click n10 "../modules/wiki_merge.md"
    click n11 "../modules/wiki_merge.md"
    click n12 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 5 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `lay_out_pages` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides.__init__` | call | [merged_pages](../modules/merged_pages.md) | 1 |
| `Sides._before` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides.in_order` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides.is_asked` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides.is_dropped` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_lay_out_files` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_lay_out_ledger` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_lay_out_other_files` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_merged_file` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_name_lost_edits` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

> References: showing 12 of 15 logical references; 3 omitted by the 12-row generated summary limit.

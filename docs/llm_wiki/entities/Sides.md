# Sides

**Location:** `src/llm_wiki_cli/services/merged_pages.py:305`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

## Description

The pages of all branches that a sync has to combine.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(commits: WikiCommits, branches: Iterable[Branch], merges: Iterable[Merge], source: Source \| None = None)` | — | — |
| `in_order` | `() -> list[Side]` | `@property` | — |
| `states` | `() -> list[SyncManifest]` | — | Return the states of all sides, and those from before. |
| `at` | `(path: str) -> list[Page]` | — | Return the pages that have this name on any side, first the one of the kept side. |
| `page` | `(version: Version) -> Page` | — | Find the same page on all other sides. It can have another name there. |
| `_linked` | `(version: Version) -> Page` | — | — |
| `_before` | `(version: Version, side: Side) -> tuple[str, str, bytes] \| None` | — | Return a page as it was before a side and those that come first: the commit, its name and its content. |
| `_own_files` | `() -> tuple[list[str], ...]` | `@cached_property` | The files that only one of the sides has brought, for each side. |
| `_has_own_files` | `() -> tuple[bool, ...]` | `@cached_property` | Whether the wiki has any of these files. Otherwise, somebody has taken the whole wiki from another side. |
| `is_dropped` | `(path: str, side: Side) -> bool` | — | Whether a person has removed a file that only this side has, although Git had taken it over without a question. |
| `_new_files` | `(step: Merge) -> set[str]` | — | Return the files that one of the commits in a rebase has added. |
| `is_asked` | `(path: str, side: Side) -> bool` | — | Whether Git has asked about a file when it has merged a side with those that come before it. |
| `after_merges` | `(*names: str) -> list[bytes]` | — | Return what a file has been after each of the merges, and right before the next one, the latest version first. |
| `edits` | `(path: str) -> list[Edit]` | — | Return what somebody has changed on the page in a file since the first merge. Git can have followed the page to a new name after that. |
| `_is_removed_again` | `(page: Page, version: Version, path: str, text: str, before: str) -> bool` | — | Whether somebody has removed a text of one side by hand after the merge had brought it. |
| `has_reached` | `(page: Page, version: Version, path: str, now: str) -> bool` | — | Whether an edited page has anything that only one side has written, or somebody has removed this again. |
| `missing_texts` | `(page: Page, version: Version, path: str, now: str) -> tuple[str, ...]` | — | Return the names of the texts that an edited page lacks, although the rest of this side has reached it. |
| `is_edited` | `(path: str, now: bytes \| None) -> bool` | — | Whether a person has changed a file since the merge, beyond the choice between the sides. |
| `has_new_lines` | `(path: str, now: bytes) -> bool` | — | Whether a file has a line that no page and no conflict in this file has. |
| `_all_lines` | `() -> frozenset[str]` | `@cached_property` | The lines of all pages that any side has changed. |
| `_names` | `() -> dict[str, list[str]]` | `@cached_property` | — |
| `names` | `(path: str) -> list[str]` | — | Return the names of a page and of all others that only differ from it in case. |
| `version_about` | `(declared: Declaration \| None) -> Version \| None` | — | Return the page of a class or module on the first side that has one. |
| `is_name_of_person` | `(path: str) -> bool` | — | Whether a person has created a page with this name on any side. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Sides (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["lay_out_pages (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["MergedSurfaces.__init__ (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n4["WorkflowWriters.__init__ (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n5["_lay_out_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n6["_lay_out_ledger (src/llm_wiki_cli/services/wiki_merge.py)"]
    n7["_lay_out_other_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n8["_merged_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n9["_name_lost_edits (src/llm_wiki_cli/services/wiki_merge.py)"]
    n10["_name_unreadable_pages (src/llm_wiki_cli/services/wiki_merge.py)"]
    n11["_OwnFiles.__init__ (src/llm_wiki_cli/services/wiki_merge.py)"]
    n12["_take_surfaces (src/llm_wiki_cli/services/wiki_merge.py)"]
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
    click n3 "../modules/merged_surfaces.md"
    click n4 "../modules/merged_surfaces.md"
    click n5 "../modules/wiki_merge.md"
    click n6 "../modules/wiki_merge.md"
    click n7 "../modules/wiki_merge.md"
    click n8 "../modules/wiki_merge.md"
    click n9 "../modules/wiki_merge.md"
    click n10 "../modules/wiki_merge.md"
    click n11 "../modules/wiki_merge.md"
    click n12 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 24 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `lay_out_pages` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `MergedSurfaces.__init__` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `WorkflowWriters.__init__` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `_lay_out_files` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_lay_out_ledger` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_lay_out_other_files` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_merged_file` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_name_lost_edits` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_name_unreadable_pages` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_OwnFiles.__init__` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_take_surfaces` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.

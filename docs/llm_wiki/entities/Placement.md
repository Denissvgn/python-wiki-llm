# _Placement

**Location:** `src/llm_wiki_cli/services/merged_pages.py:525`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

## Description

_Auto-generated from `_Placement` in `src/llm_wiki_cli/services/merged_pages.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(sides: Sides, source: Source, layout: Layout)` | — | — |
| `content` | `(path: str) -> bytes \| None` | — | — |
| `_miss` | `(*versions: Version) -> None` | — | — |
| `run` | `() -> None` | — | — |
| `_find_leftovers` | `(paths: list[str]) -> None` | — | Find the pages that Git has left under a name that no branch has now, for example between two picked commits. |
| `_stray` | `(path: str, declared: Declaration \| None) -> bool` | — | Leave an edited page to the class or module that it describes, although Git has put it under a wrong name. |
| `_files` | `() -> list[str]` | — | — |
| `_has_page_of_person` | `(path: str) -> bool` | — | Whether the wiki has the page that a person has created with this name on any side. |
| `_holder` | `(path: str, holders: dict[str, str]) -> str \| None` | — | Return the page of another class or module that keeps this name, because both only differ in case. |
| `_is_settled` | `(path: str) -> bool` | — | Whether all sides have the same page, or only one side has changed it, and the wiki has this version. |
| `_settle` | `(path: str) -> None` | — | Give a file the version that belongs there. All others need another place. |
| `_counts` | `(version: Version, page: Page) -> bool` | — | Whether a sync still needs a version of a page. If its source is left out now, the class can only have come from there to another file. |
| `_is_left_out` | `(path: str, found: Declaration \| None) -> bool` | — | Whether a file has a page whose source a sync does not read any more. |
| `_name_missing_texts` | `(page: Page, version: Version, path: str, now: str \| None = None) -> None` | — | Name what an edited page lacks. Git can have asked about lines that do not belong together, or somebody has only copied a part. |
| `_best` | `(page: Page, here: list[Version]) -> Version` | — | Return the version that stands for a file, preferably one that its side has changed. |
| `_choose` | `(path: str, page: Page, is_shared: bool, is_edited: bool) -> None` | — | Find out what somebody has decided about the texts of a page, unless nobody has seen them side by side. |
| `_is_elsewhere` | `(version: Version, page: Page) -> bool` | — | Whether Git has followed a page to its other name, or a person has decided about it. |
| `_is_dropped` | `(version: Version) -> bool` | — | Whether a person has removed a page. If a sync asks somebody to move a page of their own with this name, that does not count. |
| `_is_needed` | `(version: Version, page: Page, number: Counter) -> bool` | — | — |
| `_is_gone` | `(page: Page) -> bool` | — | Whether nothing has the class or file of a page any more. Then one history page is enough. |
| `_place_on_history_page` | `(version: Version, page: Page) -> bool` | — | Give the history page of another side the version that has the texts, unless both sides have written some. |
| `_lay_aside` | `(paths: list[str]) -> None` | — | Find a place for the versions that are not in the wiki, as far as somebody needs them. |
| `_follow_links` | `() -> None` | — | Bring back what the history pages of a side link to, for example the page of the file that had the class. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Placement (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["lay_out_pages (src/llm_wiki_cli/services/merged_pages.py)"]
    n1 --> n0
    click n0 "../modules/merged_pages.md"
    click n1 "../modules/merged_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 23 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `lay_out_pages` | call | [merged_pages](../modules/merged_pages.md) | 1 |

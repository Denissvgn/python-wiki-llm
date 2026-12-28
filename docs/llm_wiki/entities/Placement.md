# _Placement

**Location:** `src/llm_wiki_cli/services/merged_pages.py:417`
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
| `__init__` | `(sides: Sides, source_root: Path, layout: Layout)` | — | — |
| `content` | `(path: str) -> bytes \| None` | — | — |
| `_definitions` | `(found: Declaration) -> int` | — | Count how often a source file seems to define a class. A sync decides about that later. |
| `_miss` | `(*versions: Version) -> None` | — | — |
| `run` | `() -> None` | — | — |
| `_is_settled` | `(path: str) -> bool` | — | Whether all sides have the same page, or only one side has changed it, and the wiki has this version. |
| `_settle` | `(path: str) -> None` | — | Give a file the version that belongs there. All others need another place. |
| `_best` | `(page: Page, here: list[Version]) -> Version` | — | Return the version that stands for a file, preferably one that its side has changed. |
| `_choose` | `(path: str, page: Page, is_shared: bool, is_edited: bool) -> None` | — | Find out what somebody has decided about the texts of a page, unless nobody has seen them side by side. |
| `_is_elsewhere` | `(version: Version, page: Page) -> bool` | — | Whether Git has followed a page to its other name, or a person has decided about it. |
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
| [merged_pages](../modules/merged_pages.md) | 15 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `lay_out_pages` | call | [merged_pages](../modules/merged_pages.md) | 1 |

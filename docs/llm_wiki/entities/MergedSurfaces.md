# MergedSurfaces

**Location:** `src/llm_wiki_cli/services/merged_surfaces.py:118`
**Kind:** Class
**Bases:** —
**Module:** [merged_surfaces](../modules/merged_surfaces.md)

## Description

Tell the sync about the pages that only the index of another branch names, and keep the texts of all branches.

If it is uncertain to which function a text in the wiki belongs, this says
nothing about all functions with this name. Then the sync decides as if
nobody had told it anything, and may stop.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(sides: Sides, layout: Layout, taken: Set[str])` | — | — |
| `find` | `() -> None` | — | — |
| `_separate_texts` | `() -> None` | — | Give a page the text of its own function if the branches have created pages with the same name for different functions. |
| `_content` | `(path: str) -> bytes \| None` | — | — |
| `_now` | `(path: str) -> _Page` | — | — |
| `_has` | `(version: _Version) -> bool` | — | — |
| `_then` | `(version: _Version) -> _Page` | — | — |
| `_page` | `(commit: str, path: str) -> _Page` | — | — |
| `_has_text` | `(path: str) -> bool` | — | Whether a file has a generated page on which somebody has written, or one that Git has not finished. |
| `_source` | `(path: str) -> str \| None` | — | Return the file of the function on a page, if the page is one that a branch has under this name. |
| `_before` | `(name: str, *pages: str) -> list[str \| None]` | — | Return the texts that these pages had before the branches. |
| `_bring_texts` | `(name: str, path: str, source: str) -> None` | — | Bring a text to the page of its function if another branch has changed it on a page with another name, and nobody has changed it here. |
| `_can_go` | `(name: str, path: str, page: str) -> bool` | — | Whether a page has no text, or one that is also on the other ``page`` of its function or in a commit. |
| `_collect_texts` | `() -> None` | — | Remember what each branch has written about its functions, unless a person has changed the page since then. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MergedSurfaces (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n1["lay_out (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    click n0 "../modules/merged_surfaces.md"
    click n1 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_surfaces](../modules/merged_surfaces.md) | 14 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `lay_out` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |

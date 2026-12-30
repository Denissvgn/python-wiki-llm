# Page

**Location:** `src/llm_wiki_cli/services/merged_pages.py:183`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

**Decorators:** `@dataclass(frozen=True, eq=False)`

## Description

The page of one class or module on all sides that have it, in the order in which a sync adds them.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `versions` | `tuple[Version, ...]` | *required* | — |
| `earlier` | `Mapping[int, tuple[str, bytes]]` | `field(repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `others` | `(version: Version) -> list[Version]` | — | — |
| `before` | `(version: Version) -> list[bytes]` | — | Return the page from before a side. The first side has a base with each of the other ones. |
| `is_changed` | `(version: Version) -> bool` | — | Whether a side has changed the page. |
| `written` | `(version: Version) -> dict[Key, tuple[str, str]]` | — | Return what people of only this side have written, each text with the one from before. |
| `has_dropped` | `(version: Version) -> bool` | — | Whether a side has removed what a person had written on the page before. |
| `has_more` | `(now: bytes, version: Version) -> bool` | — | Whether a file has a text of a person that is new and that one of the versions lacks. |
| `is_merged` | `(now: bytes) -> bool` | — | Whether a file has the changes of all sides, and nothing of another page. |
| `texts` | `() -> Versions` | — | Return the first and the last version of the page with the one from before. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Page (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement._best (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["_Placement._choose (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["_Placement._counts (src/llm_wiki_cli/services/merged_pages.py)"]
    n4["_Placement._is_elsewhere (src/llm_wiki_cli/services/merged_pages.py)"]
    n5["_Placement._is_gone (src/llm_wiki_cli/services/merged_pages.py)"]
    n6["_Placement._is_needed (src/llm_wiki_cli/services/merged_pages.py)"]
    n7["_Placement._name_missing_texts (src/llm_wiki_cli/services/merged_pages.py)"]
    n8["_Placement._place_on_history_page (src/llm_wiki_cli/services/merged_pages.py)"]
    n9["page_before (src/llm_wiki_cli/services/merged_pages.py)"]
    n10["Sides._is_removed_again (src/llm_wiki_cli/services/merged_pages.py)"]
    n11["Sides._linked (src/llm_wiki_cli/services/merged_pages.py)"]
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
    click n3 "../modules/merged_pages.md"
    click n4 "../modules/merged_pages.md"
    click n5 "../modules/merged_pages.md"
    click n6 "../modules/merged_pages.md"
    click n7 "../modules/merged_pages.md"
    click n8 "../modules/merged_pages.md"
    click n9 "../modules/merged_pages.md"
    click n10 "../modules/merged_pages.md"
    click n11 "../modules/merged_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 8 | `earlier`, `versions` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement._best` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._choose` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._counts` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._is_elsewhere` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._is_gone` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._is_needed` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._name_missing_texts` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._place_on_history_page` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `page_before` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides._is_removed_again` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides._linked` | call | [merged_pages](../modules/merged_pages.md) | 1 |
| `Sides._linked` | type_reference | [merged_pages](../modules/merged_pages.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.

# Version

**Location:** `src/llm_wiki_cli/services/merged_pages.py:149`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

**Decorators:** `@dataclass(frozen=True, eq=False)`

## Description

The page of a class or module as one side has it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `side` | `int` | *required* | — |
| `declaration` | `Declaration` | *required* | — |
| `data` | `bytes` | `field(repr=False)` | — |
| `state` | `SyncManifest` | `field(repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `key` | `() -> tuple[int, str]` | `@property` | — |
| `text` | `() -> str` | `@property` | — |
| `headings` | `() -> tuple[str, ...]` | `@property` | — |
| `generated` | `() -> list[Mapping]` | — | Return the texts that the last sync of this side has written on the page. |
| `has_own_text` | `(others: Iterable[bytes] = ()) -> bool` | — | Whether a person has written something on this page that none of the other ones has. |
| `own_texts` | `() -> dict[Key, str]` | — | Return what a person has written on this page. |
| `number` | `() -> int` | — | Return how many pages the branch has for this class. A file can define it several times. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Version (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement._best (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["_Placement._counts (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["_Placement._is_dropped (src/llm_wiki_cli/services/merged_pages.py)"]
    n4["_Placement._is_elsewhere (src/llm_wiki_cli/services/merged_pages.py)"]
    n5["_Placement._is_needed (src/llm_wiki_cli/services/merged_pages.py)"]
    n6["_Placement._miss (src/llm_wiki_cli/services/merged_pages.py)"]
    n7["_Placement._name_missing_texts (src/llm_wiki_cli/services/merged_pages.py)"]
    n8["_Placement._place_on_history_page (src/llm_wiki_cli/services/merged_pages.py)"]
    n9["Page.before (src/llm_wiki_cli/services/merged_pages.py)"]
    n10["Page.has_dropped (src/llm_wiki_cli/services/merged_pages.py)"]
    n11["Page.has_more (src/llm_wiki_cli/services/merged_pages.py)"]
    n12["Page.is_changed (src/llm_wiki_cli/services/merged_pages.py)"]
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
    click n8 "../modules/merged_pages.md"
    click n9 "../modules/merged_pages.md"
    click n10 "../modules/merged_pages.md"
    click n11 "../modules/merged_pages.md"
    click n12 "../modules/merged_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 7 | `data`, `declaration`, `path`, `side`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement._best` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._counts` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._is_dropped` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._is_elsewhere` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._is_needed` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._miss` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._name_missing_texts` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_Placement._place_on_history_page` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Page.before` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Page.has_dropped` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Page.has_more` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Page.is_changed` | type_reference | [merged_pages](../modules/merged_pages.md) | — |

> References: showing 12 of 25 logical references; 13 omitted by the 12-row generated summary limit.

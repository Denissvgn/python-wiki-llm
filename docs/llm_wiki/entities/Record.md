# _Record

**Location:** `src/llm_wiki_cli/services/unrecorded_pages.py:69`
**Kind:** Class
**Bases:** —
**Module:** [unrecorded_pages](../modules/unrecorded_pages.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What a merged branch has recorded about a page.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `manifest` | `SyncManifest` | *required* | — |
| `page` | `str` | *required* | — |
| `base` | `str \| None` | `None` | — |
| `order` | `int` | `0` | — |
| `is_side` | `bool` | `False` | — |
| `gone` | `SyncManifest \| None` | `field(default=None, repr=False)` | — |
| `sides` | `tuple[tuple[SyncManifest, str], ...]` | `field(default=(), repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `owner` | `() -> ManifestPageSource` | `@property` | — |
| `tombstone` | `() -> ManifestTombstone` | `@property` | Return the evidence for the content of the page, as if its declaration were gone. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Record (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1["_Decisions.__init__ (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n2["_Decisions._own_record (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n3["_Decisions._part (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n4["_Decisions._settle_former (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n5["_Decisions._settle_second (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n6["_Decisions._take_over (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n7["_Records.add (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n8["_Search._is_next_to_it (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n9["_Search._records_of (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/unrecorded_pages.md"
    click n1 "../modules/unrecorded_pages.md"
    click n2 "../modules/unrecorded_pages.md"
    click n3 "../modules/unrecorded_pages.md"
    click n4 "../modules/unrecorded_pages.md"
    click n5 "../modules/unrecorded_pages.md"
    click n6 "../modules/unrecorded_pages.md"
    click n7 "../modules/unrecorded_pages.md"
    click n8 "../modules/unrecorded_pages.md"
    click n9 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unrecorded_pages](../modules/unrecorded_pages.md) | 2 | `base`, `gone`, `is_side`, `manifest`, `order`, `page`, `sides` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Decisions.__init__` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._own_record` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `_Decisions._own_record` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._part` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._settle_former` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._settle_second` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._take_over` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `_Decisions._take_over` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Records.add` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Search._is_next_to_it` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Search._records_of` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `_Search._records_of` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.

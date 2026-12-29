# _Found

**Location:** `src/llm_wiki_cli/services/unrecorded_pages.py:50`
**Kind:** Class
**Bases:** —
**Module:** [unrecorded_pages](../modules/unrecorded_pages.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A page that the manifest does not know, or that belongs to something else than it says.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `declaration` | `Declaration` | *required* | — |
| `text` | `str` | *required* | — |
| `data` | `bytes` | `field(repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `former` | `() -> bool` | `@property` | — |
| `scope` | `() -> str` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Found (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1["_Decisions.__init__ (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n2["_Decisions._part (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n3["_Decisions._settle_former (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n4["_Decisions._settle_second (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n5["_Decisions._take_over (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n6["_Decisions._tell_kept (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n7["_Decisions.settle (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n8["_Records._name (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n9["_Records.add (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n10["_Search._is_from_hidden_merge (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n11["_Search._is_ours (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n12["_Search._side_record (src/llm_wiki_cli/services/unrecorded_pages.py)"]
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
    click n10 "../modules/unrecorded_pages.md"
    click n11 "../modules/unrecorded_pages.md"
    click n12 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unrecorded_pages](../modules/unrecorded_pages.md) | 2 | `data`, `declaration`, `path`, `text` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Decisions.__init__` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._part` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._settle_former` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._settle_second` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._take_over` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._tell_kept` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions.settle` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Records._name` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Records.add` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Search._is_from_hidden_merge` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Search._is_ours` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Search._side_record` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.

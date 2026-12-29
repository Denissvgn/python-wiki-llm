# _Part

**Location:** `src/llm_wiki_cli/services/unrecorded_pages.py:96`
**Kind:** Class
**Bases:** —
**Module:** [unrecorded_pages](../modules/unrecorded_pages.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What one branch has on the page of a class or module.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `order` | `int` | *required* | — |
| `file` | `str` | *required* | — |
| `text` | `str` | `field(repr=False)` | — |
| `before` | `str \| None` | `field(repr=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Part (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1["_Decisions._combined (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n2["_Decisions._part (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n3["_Decisions._place_of (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/unrecorded_pages.md"
    click n1 "../modules/unrecorded_pages.md"
    click n2 "../modules/unrecorded_pages.md"
    click n3 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unrecorded_pages](../modules/unrecorded_pages.md) | 0 | `before`, `file`, `order`, `text` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Decisions._combined` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._part` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `_Decisions._part` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_Decisions._place_of` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |

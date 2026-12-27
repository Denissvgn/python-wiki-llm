# RetainedPage

**Location:** `src/llm_wiki_cli/services/page_custody.py:47`
**Kind:** Class
**Bases:** —
**Module:** [page_custody](../modules/page_custody.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The page of a declaration that is gone, under the name it has from now on.

An occurrence counts the definitions of a class in one file. The number of
a retained definition is always higher than those of the current ones.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `recorded` | `ManifestPageSource` | *required* | — |
| `owner` | `ManifestPageSource` | *required* | — |
| `old_path` | `str` | *required* | — |
| `source_path` | `str` | *required* | — |
| `final_path` | `str` | *required* | — |
| `retired` | `bool` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `moved` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RetainedPage (src/llm_wiki_cli/services/page_custody.py)"]
    n1["_retained_pages (src/llm_wiki_cli/services/page_custody.py)"]
    n2["_retained_page_repairs (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/page_custody.md"
    click n1 "../modules/page_custody.md"
    click n2 "../modules/sync_transitions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [page_custody](../modules/page_custody.md) | 1 | `final_path`, `old_path`, `owner`, `recorded`, `retired`, `source_path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_retained_pages` | call | [page_custody](../modules/page_custody.md) | 1 |
| `_retained_pages` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_retained_page_repairs` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |

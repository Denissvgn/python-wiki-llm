# Origin

**Location:** `src/llm_wiki_cli/services/merged_pages.py:40`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The page that a file of the wiki has, as a commit has recorded it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `commit` | `str` | *required* | — |
| `page` | `str` | *required* | — |
| `base` | `str \| None` | *required* | — |
| `order` | `int` | `0` | — |
| `others` | `tuple[tuple[str, str], ...]` | `()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Origin (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement.run (src/llm_wiki_cli/services/merged_pages.py)"]
    n1 --> n0
    click n0 "../modules/merged_pages.md"
    click n1 "../modules/merged_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 0 | `base`, `commit`, `order`, `others`, `page` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement.run` | call | [merged_pages](../modules/merged_pages.md) | 1 |

# _Page

**Location:** `src/llm_wiki_cli/services/merged_surfaces.py:38`
**Kind:** Class
**Bases:** —
**Module:** [merged_surfaces](../modules/merged_surfaces.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A flow or workflow page, as far as this module has to know it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `entry` | `str \| None` | *required* | — |
| `written` | `str \| None` | *required* | — |
| `generated` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `read` | `(path: str, data: bytes \| None) -> _Page` | `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Page (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n1["_Page.read (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n2["MergedSurfaces._now (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n3["MergedSurfaces._page (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n4["MergedSurfaces._then (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/merged_surfaces.md"
    click n1 "../modules/merged_surfaces.md"
    click n2 "../modules/merged_surfaces.md"
    click n3 "../modules/merged_surfaces.md"
    click n4 "../modules/merged_surfaces.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_surfaces](../modules/merged_surfaces.md) | 1 | `entry`, `generated`, `written` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Page.read` | call | [merged_surfaces](../modules/merged_surfaces.md) | 2 |
| `_Page.read` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `MergedSurfaces._now` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `MergedSurfaces._page` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `MergedSurfaces._then` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |

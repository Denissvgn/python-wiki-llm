# _Version

**Location:** `src/llm_wiki_cli/services/merged_surfaces.py:59`
**Kind:** Class
**Bases:** —
**Module:** [merged_surfaces](../modules/merged_surfaces.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A flow or workflow page as the index of a branch has it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `commit` | `str` | *required* | — |
| `path` | `str` | *required* | — |
| `source` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Version (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n1["MergedSurfaces.__init__ (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n2["MergedSurfaces._has (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n3["MergedSurfaces._then (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/merged_surfaces.md"
    click n1 "../modules/merged_surfaces.md"
    click n2 "../modules/merged_surfaces.md"
    click n3 "../modules/merged_surfaces.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_surfaces](../modules/merged_surfaces.md) | 0 | `commit`, `path`, `source` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `MergedSurfaces.__init__` | call | [merged_surfaces](../modules/merged_surfaces.md) | 1 |
| `MergedSurfaces._has` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `MergedSurfaces._then` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |

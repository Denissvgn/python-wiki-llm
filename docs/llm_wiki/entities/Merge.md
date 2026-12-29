# Merge

**Location:** `src/llm_wiki_cli/services/unfinished_merges.py:35`
**Kind:** Class
**Bases:** —
**Module:** [unfinished_merges](../modules/unfinished_merges.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Two branches that Git combines, or has combined.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `ours` | `str` | *required* | — |
| `theirs` | `str` | *required* | — |
| `earlier` | `tuple[str, ...]` | `()` | — |
| `result` | `str \| None` | `None` | — |
| `in_progress` | `bool` | `False` | — |
| `options` | `tuple[str, ...]` | `()` | — |
| `added` | `tuple[str, ...]` | `()` | — |
| `steps` | `tuple[Merge, ...]` | `()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `sides` | `() -> tuple[str, str]` | `@property` | — |
| `base` | `() -> str \| None` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Merge (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n1["Sides.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["Sides._new_files (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["_copy (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n4["_is_applied (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n5["_Search._decided (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n6["_Search._is_copy (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n7["_Search._join (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n8["_Search._rebases (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n9["_Search._with_copy (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n10["_Search._without_known (src/llm_wiki_cli/services/unfinished_merges.py)"]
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
    click n0 "../modules/unfinished_merges.md"
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/unfinished_merges.md"
    click n4 "../modules/unfinished_merges.md"
    click n5 "../modules/unfinished_merges.md"
    click n6 "../modules/unfinished_merges.md"
    click n7 "../modules/unfinished_merges.md"
    click n8 "../modules/unfinished_merges.md"
    click n9 "../modules/unfinished_merges.md"
    click n10 "../modules/unfinished_merges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unfinished_merges](../modules/unfinished_merges.md) | 2 | `added`, `earlier`, `in_progress`, `options`, `ours`, `result`, `steps`, `theirs` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Sides.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides._new_files` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_copy` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |
| `_copy` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_is_applied` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._decided` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |
| `_Search._is_copy` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._join` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._rebases` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |
| `_Search._rebases` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._with_copy` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._without_known` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |

> References: showing 12 of 27 logical references; 15 omitted by the 12-row generated summary limit.

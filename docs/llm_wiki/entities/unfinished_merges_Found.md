# _Found

**Location:** `src/llm_wiki_cli/services/unfinished_merges.py:177`
**Kind:** Class
**Bases:** —
**Module:** [unfinished_merges](../modules/unfinished_merges.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What the history of a commit has: one state of the wiki, or several ones that nobody has combined yet.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `state` | `str \| None` | `None` | — |
| `older` | `tuple[str, str] \| None` | `None` | — |
| `is_changed` | `bool` | `False` | — |
| `branches` | `tuple[Branch, ...]` | `()` | — |
| `merges` | `tuple[Merge, ...]` | `()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Found (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n1["_Search._decided (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n2["_Search._join (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n3["_Search._latest (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n4["_Search._state (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n5["_Search._with_changed_rebase (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n6["_Search._with_copy (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n7["_Search._with_steps (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n8["_Search.current (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n9["_Search.found (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/unfinished_merges.md"
    click n1 "../modules/unfinished_merges.md"
    click n2 "../modules/unfinished_merges.md"
    click n3 "../modules/unfinished_merges.md"
    click n4 "../modules/unfinished_merges.md"
    click n5 "../modules/unfinished_merges.md"
    click n6 "../modules/unfinished_merges.md"
    click n7 "../modules/unfinished_merges.md"
    click n8 "../modules/unfinished_merges.md"
    click n9 "../modules/unfinished_merges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unfinished_merges](../modules/unfinished_merges.md) | 0 | `branches`, `is_changed`, `merges`, `older`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Search._decided` | call | [unfinished_merges](../modules/unfinished_merges.md) | 4 |
| `_Search._decided` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._join` | call | [unfinished_merges](../modules/unfinished_merges.md) | 2 |
| `_Search._join` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._latest` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._state` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._with_changed_rebase` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._with_copy` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |
| `_Search._with_copy` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._with_steps` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search.current` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search.found` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.

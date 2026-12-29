# _OwnFiles

**Location:** `src/llm_wiki_cli/services/wiki_merge.py:144`
**Kind:** Class
**Bases:** —
**Module:** [wiki_merge](../modules/wiki_merge.md)

## Description

The pages in the wiki that no side has recorded for a class or module.

Somebody can have given one of them another name. Git can also have put a
text into the file of a class, but this file gets its own page back.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(sides: Sides, misplaced: Mapping[str, str])` | — | — |
| `_data` | `() -> list[bytes]` | `@cached_property` | — |
| `_texts` | `() -> frozenset[str]` | `@cached_property` | — |
| `has` | `(text: str) -> bool` | — | Whether one of these files has exactly this text. |
| `has_part` | `(text: str) -> bool` | — | Whether one of these files has a whole text, maybe next to others. |
| `has_result` | `(path: str) -> bool` | — | Whether one of these files has what Git has made of another one in a merge. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_OwnFiles (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1["_lay_out_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n2["_merged_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/wiki_merge.md"
    click n1 "../modules/wiki_merge.md"
    click n2 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_merge](../modules/wiki_merge.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_lay_out_files` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_merged_file` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

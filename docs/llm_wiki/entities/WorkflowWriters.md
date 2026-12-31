# WorkflowWriters

**Location:** `src/llm_wiki_cli/services/merged_surfaces.py:88`
**Kind:** Class
**Bases:** —
**Module:** [merged_surfaces](../modules/merged_surfaces.md)

## Description

Find the branches that write about the function that a workflow page describes now.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(sides: Sides, source: Source \| None)` | — | — |
| `_files` | `(path: str) -> list[str \| None]` | — | — |
| `_versions` | `(path: str) -> dict[int, str]` | — | — |
| `others` | `(path: str, page: str \| None, former: str \| None = None) -> set[int]` | — | Return the numbers of the sides whose version of a workflow page is about another function. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkflowWriters (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n1["_lay_out_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n2["_take_surfaces (src/llm_wiki_cli/services/wiki_merge.py)"]
    n3["ConflictResolver._combined (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/merged_surfaces.md"
    click n1 "../modules/wiki_merge.md"
    click n2 "../modules/wiki_merge.md"
    click n3 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_surfaces](../modules/merged_surfaces.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_lay_out_files` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `_take_surfaces` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `ConflictResolver._combined` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |

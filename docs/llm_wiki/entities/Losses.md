# Losses

**Location:** `src/llm_wiki_cli/services/merge_conflicts.py:52`
**Kind:** Class
**Bases:** —
**Module:** [merge_conflicts](../modules/merge_conflicts.md)

## Description

Follow each text to the branch that has written it, while one version after the other comes together.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(first: int \| None)` | — | — |
| `start` | `(first: int \| None) -> None` | — | Begin with all texts of one branch. |
| `follow` | `(combined: Combined, other: int) -> None` | — | Remember what has become of the texts when the version of another branch has come. |
| `rows` | `() -> list[tuple[int, tuple[str, ...]]]` | — | Return the names of the lost texts for each branch. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Losses (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n1["_Decisions._combined (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n2["_merged_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/merge_conflicts.md"
    click n1 "../modules/unrecorded_pages.md"
    click n2 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_conflicts](../modules/merge_conflicts.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Decisions._combined` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `_merged_file` | call | [wiki_merge](../modules/wiki_merge.md) | 2 |

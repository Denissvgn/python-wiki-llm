# Branch

**Location:** `src/llm_wiki_cli/services/unfinished_merges.py:54`
**Kind:** Class
**Bases:** —
**Module:** [unfinished_merges](../modules/unfinished_merges.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One of the branches that a sync has to combine.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `commit` | `str` | *required* | — |
| `earlier` | `tuple[str, ...]` | `()` | — |
| `merge` | `Merge \| None` | `None` | — |
| `is_copied` | `bool` | `False` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `base` | `() -> str \| None` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Branch (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n1["Side.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["Sides.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["_is_taken_back (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n4["_Search._join (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n5["_Search._with_copy (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n6["unfinished_merges (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n7["WikiCommits._unfinished (src/llm_wiki_cli/services/wiki_commits.py)"]
    n8["WikiCommits.branches (src/llm_wiki_cli/services/wiki_commits.py)"]
    n9["ConflictResolver.__init__ (src/llm_wiki_cli/services/wiki_merge.py)"]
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
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/unfinished_merges.md"
    click n4 "../modules/unfinished_merges.md"
    click n5 "../modules/unfinished_merges.md"
    click n6 "../modules/unfinished_merges.md"
    click n7 "../modules/wiki_commits.md"
    click n8 "../modules/wiki_commits.md"
    click n9 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unfinished_merges](../modules/unfinished_merges.md) | 1 | `commit`, `earlier`, `is_copied`, `merge` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Side.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_is_taken_back` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search._join` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |
| `_Search._with_copy` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |
| `unfinished_merges` | type_reference | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `WikiCommits._unfinished` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `WikiCommits.branches` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `ConflictResolver.__init__` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |

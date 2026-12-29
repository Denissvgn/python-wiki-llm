# _Choice

**Location:** `src/llm_wiki_cli/services/merge_conflicts.py:175`
**Kind:** Class
**Bases:** —
**Module:** [merge_conflicts](../modules/merge_conflicts.md)

## Description

Decide about one text after the other. What somebody has ``chosen`` comes from the pages after the merges, the latest one first.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `() -> None` | — | — |
| `__call__` | `(key: Key, ours: str, theirs: str, base: str \| None, is_generated: Callable[[str], bool], chosen: Iterable[str \| None]) -> str` | — | — |
| `result` | `(text: str) -> Combined` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Choice (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n1["_combine_parts (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n2["combine_described (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n3["combine_index (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n4["combine_section (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n5["combine_whole (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/merge_conflicts.md"
    click n1 "../modules/merge_conflicts.md"
    click n2 "../modules/merge_conflicts.md"
    click n3 "../modules/merge_conflicts.md"
    click n4 "../modules/merge_conflicts.md"
    click n5 "../modules/merge_conflicts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_conflicts](../modules/merge_conflicts.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_combine_parts` | type_reference | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `combine_described` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |
| `combine_index` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |
| `combine_section` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |
| `combine_whole` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |

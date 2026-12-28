# _Page

**Location:** `src/llm_wiki_cli/services/merge_conflicts.py:293`
**Kind:** Class
**Bases:** —
**Module:** [merge_conflicts](../modules/merge_conflicts.md)

## Description

The texts of people on the page of a class or module.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(markdown: str, headings: tuple[str, ...], known: Mapping[str, Any], starts: Mapping[str, str] \| None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Page (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n1["combine_described (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n2["own_texts (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n3["texts_on_page (src/llm_wiki_cli/services/merge_conflicts.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/merge_conflicts.md"
    click n1 "../modules/merge_conflicts.md"
    click n2 "../modules/merge_conflicts.md"
    click n3 "../modules/merge_conflicts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_conflicts](../modules/merge_conflicts.md) | 1 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `combine_described` | call | [merge_conflicts](../modules/merge_conflicts.md) | 3 |
| `own_texts` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |
| `texts_on_page` | call | [merge_conflicts](../modules/merge_conflicts.md) | 1 |

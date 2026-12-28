# _Merged

**Location:** `src/llm_wiki_cli/services/wiki_merge.py:171`
**Kind:** Class
**Bases:** —
**Module:** [wiki_merge](../modules/wiki_merge.md)

**Decorators:** `@dataclass`

## Description

A file with the changes of the sides so far.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `text` | `str \| None` | *required* | — |
| `side` | `Side \| None` | *required* | — |
| `dropped` | `list[Dropped]` | `field(default_factory=list)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Merged (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1["_merged_file (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    click n0 "../modules/wiki_merge.md"
    click n1 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_merge](../modules/wiki_merge.md) | 0 | `dropped`, `side`, `text` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_merged_file` | call | [wiki_merge](../modules/wiki_merge.md) | 2 |
| `_merged_file` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

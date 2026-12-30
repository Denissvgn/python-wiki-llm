# Resolution

**Location:** `src/llm_wiki_cli/services/wiki_merge.py:56`
**Kind:** Class
**Bases:** —
**Module:** [wiki_merge](../modules/wiki_merge.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The new text of a file, or the reason why a person has to decide.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `text` | `str \| None` | `None` | — |
| `action` | `str` | `''` | — |
| `reason` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Resolution (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1["_resolved_file (src/llm_wiki_cli/services/team.py)"]
    n2["ConflictResolver._combined (src/llm_wiki_cli/services/wiki_merge.py)"]
    n3["ConflictResolver._page_of (src/llm_wiki_cli/services/wiki_merge.py)"]
    n4["ConflictResolver._recorded (src/llm_wiki_cli/services/wiki_merge.py)"]
    n5["ConflictResolver.resolve (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/wiki_merge.md"
    click n1 "../modules/team.md"
    click n2 "../modules/wiki_merge.md"
    click n3 "../modules/wiki_merge.md"
    click n4 "../modules/wiki_merge.md"
    click n5 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_merge](../modules/wiki_merge.md) | 0 | `action`, `reason`, `text` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_resolved_file` | call | [team](../modules/team.md) | 1 |
| `ConflictResolver._combined` | call | [wiki_merge](../modules/wiki_merge.md) | 4 |
| `ConflictResolver._combined` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `ConflictResolver._page_of` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `ConflictResolver._page_of` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `ConflictResolver._recorded` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `ConflictResolver.resolve` | call | [wiki_merge](../modules/wiki_merge.md) | 3 |
| `ConflictResolver.resolve` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

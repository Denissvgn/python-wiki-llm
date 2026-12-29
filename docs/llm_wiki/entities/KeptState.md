# KeptState

**Location:** `src/llm_wiki_cli/services/wiki_merge.py:45`
**Kind:** Class
**Bases:** —
**Module:** [wiki_merge](../modules/wiki_merge.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The complete state of one side, with the files that the wiki lacks or has from the other side.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `commit` | `str` | *required* | — |
| `manifest` | `SyncManifest` | *required* | — |
| `files` | `Mapping[str, bytes]` | *required* | — |
| `current` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["KeptState (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1["state_to_keep (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1 --> n0
    click n0 "../modules/wiki_merge.md"
    click n1 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_merge](../modules/wiki_merge.md) | 0 | `commit`, `current`, `files`, `manifest` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `state_to_keep` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |
| `state_to_keep` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

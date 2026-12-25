# PageOwnership

**Location:** `src/llm_wiki_cli/services/drift_owners.py:55`
**Kind:** Class
**Bases:** —
**Module:** [drift_owners](../modules/drift_owners.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Candidate destinations only. Missing rows cannot prove absence with gaps.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base` | `EndpointOwnership` | *required* | — |
| `head` | `EndpointOwnership` | *required* | — |
| `changed_paths` | `frozenset[str]` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |
| `unread` | `frozenset[str]` | `frozenset()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageOwnership (src/llm_wiki_cli/services/drift_owners.py)"]
    n1["build_page_ownership (src/llm_wiki_cli/services/drift_owners.py)"]
    n1 --> n0
    click n0 "../modules/drift_owners.md"
    click n1 "../modules/drift_owners.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_owners](../modules/drift_owners.md) | 0 | `base`, `changed_paths`, `evidence`, `head`, `unread` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_page_ownership` | call | [drift_owners](../modules/drift_owners.md) | 1 |
| `build_page_ownership` | type_reference | [drift_owners](../modules/drift_owners.md) | — |

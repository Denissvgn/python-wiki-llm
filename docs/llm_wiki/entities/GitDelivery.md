# GitDelivery

**Location:** `src/llm_wiki_cli/services/wiki_git_delivery.py:34`
**Kind:** Class
**Bases:** —
**Module:** [wiki_git_delivery](../modules/wiki_git_delivery.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Explicit outgoing commits for a handoff, separate from ordinary sync.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base` | `str` | *required* | — |
| `head` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitDelivery (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n1["src/llm_wiki_cli/services/sync_runtime.py"]
    n2["_check_handoff (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n3["_check_proposal (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n4["check_proposed_delivery (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/wiki_git_delivery.md"
    click n1 "../modules/sync_runtime.md"
    click n2 "../modules/wiki_git_delivery.md"
    click n3 "../modules/wiki_git_delivery.md"
    click n4 "../modules/wiki_git_delivery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_git_delivery](../modules/wiki_git_delivery.md) | 0 | `base`, `head` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `sync_runtime` | import | [sync_runtime](../modules/sync_runtime.md) | — |
| `_check_handoff` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `_check_proposal` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `check_proposed_delivery` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |

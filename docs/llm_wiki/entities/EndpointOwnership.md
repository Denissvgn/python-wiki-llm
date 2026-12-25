# EndpointOwnership

**Location:** `src/llm_wiki_cli/services/drift_owners.py:61`
**Kind:** Class
**Bases:** —
**Module:** [drift_owners](../modules/drift_owners.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `EndpointOwnership` in `src/llm_wiki_cli/services/drift_owners.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `pages` | `Mapping[str, tuple[OwnedPage, ...]]` | *required* | — |
| `unread` | `frozenset[str]` | `frozenset()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EndpointOwnership (src/llm_wiki_cli/services/drift_owners.py)"]
    n1["_join (src/llm_wiki_cli/services/drift_mapping.py)"]
    n2["_capture_page_owners (src/llm_wiki_cli/services/drift_owners.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_owners.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_owners.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_owners](../modules/drift_owners.md) | 0 | `pages`, `unread` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_join` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_capture_page_owners` | call | [drift_owners](../modules/drift_owners.md) | 1 |
| `_capture_page_owners` | type_reference | [drift_owners](../modules/drift_owners.md) | — |

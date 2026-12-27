# PageCustody

**Location:** `src/llm_wiki_cli/services/page_custody.py:67`
**Kind:** Class
**Bases:** —
**Module:** [page_custody](../modules/page_custody.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Current owners with the recorded owners they continue, and all other pages.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `origins` | `Mapping[ManifestPageSource, ManifestPageSource]` | *required* | — |
| `revived` | `Mapping[ManifestPageSource, str]` | *required* | — |
| `retained` | `tuple[RetainedPage, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageCustody (src/llm_wiki_cli/services/page_custody.py)"]
    n1["trace_page_custody (src/llm_wiki_cli/services/page_custody.py)"]
    n2["_trace_custody (src/llm_wiki_cli/services/sync_transitions.py)"]
    n3["source_page_custody (src/llm_wiki_cli/services/sync_transitions.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/page_custody.md"
    click n1 "../modules/page_custody.md"
    click n2 "../modules/sync_transitions.md"
    click n3 "../modules/sync_transitions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [page_custody](../modules/page_custody.md) | 0 | `origins`, `retained`, `revived` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `trace_page_custody` | call | [page_custody](../modules/page_custody.md) | 1 |
| `trace_page_custody` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_trace_custody` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |
| `source_page_custody` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |

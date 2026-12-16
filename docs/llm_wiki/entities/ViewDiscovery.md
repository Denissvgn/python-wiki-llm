# ViewDiscovery

**Location:** `src/llm_wiki_cli/services/drift_views.py:41`
**Kind:** Class
**Bases:** —
**Module:** [drift_views](../modules/drift_views.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `ViewDiscovery` in `src/llm_wiki_cli/services/drift_views.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `pages` | `tuple[ViewPage, ...]` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ViewDiscovery (src/llm_wiki_cli/services/drift_views.py)"]
    n1["src/llm_wiki_cli/services/drift_mapping.py"]
    n2["discover_views (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_views.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_views](../modules/drift_views.md) | 0 | `evidence`, `pages` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `discover_views` | call | [drift_views](../modules/drift_views.md) | 1 |
| `discover_views` | type_reference | [drift_views](../modules/drift_views.md) | — |

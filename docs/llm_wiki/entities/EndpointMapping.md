# EndpointMapping

**Location:** `src/llm_wiki_cli/services/drift_mapping.py:65`
**Kind:** Class
**Bases:** —
**Module:** [drift_mapping](../modules/drift_mapping.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `EndpointMapping` in `src/llm_wiki_cli/services/drift_mapping.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `sha` | `str` | *required* | — |
| `paths` | `frozenset[str]` | *required* | — |
| `targets` | `tuple[PageTarget, ...]` | *required* | — |
| `lookup` | `SectionDiscovery` | *required* | — |
| `views` | `ViewDiscovery` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EndpointMapping (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1["_destinations (src/llm_wiki_cli/services/drift_mapping.py)"]
    n2["_identities (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_mapping.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_mapping.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_mapping](../modules/drift_mapping.md) | 0 | `lookup`, `paths`, `sha`, `targets`, `views` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_destinations` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_identities` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |

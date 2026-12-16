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
    n1["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_destinations (src/llm_wiki_cli/services/drift_mapping.py)"]
    n3["_identities (src/llm_wiki_cli/services/drift_mapping.py)"]
    n4["project_inventory (src/llm_wiki_cli/services/drift_projection.py)"]
    n5["project_sources (src/llm_wiki_cli/services/drift_projection.py)"]
    n6["project_views (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/drift_mapping.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_mapping.md"
    click n3 "../modules/drift_mapping.md"
    click n4 "../modules/drift_projection.md"
    click n5 "../modules/drift_projection.md"
    click n6 "../modules/drift_view_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_mapping](../modules/drift_mapping.md) | 0 | `lookup`, `paths`, `sha`, `targets`, `views` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_destinations` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_identities` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `project_inventory` | type_reference | [drift_projection](../modules/drift_projection.md) | — |
| `project_sources` | type_reference | [drift_projection](../modules/drift_projection.md) | — |
| `project_views` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |

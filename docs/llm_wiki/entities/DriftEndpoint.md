# DriftEndpoint

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:66`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DriftEndpoint` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `sha` | `str` | *required* | — |
| `root` | `Path` | *required* | — |
| `source_present` | `bool` | *required* | — |
| `accepted` | `DriftSource` | *required* | — |
| `proposed` | `DriftSource` | *required* | — |
| `changed_controls` | `tuple[str, ...]` | *required* | — |
| `specs` | `Mapping[str, PathOutcome]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftEndpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_resolve_graph (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n2["src/llm_wiki_cli/services/drift_mapping.py"]
    n3["_observe (src/llm_wiki_cli/services/drift_openapi.py)"]
    n4["_wiki_root (src/llm_wiki_cli/services/drift_sections.py)"]
    n5["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n6["read_recorded_ownership (src/llm_wiki_cli/services/drift_sections.py)"]
    n7["_candidates (src/llm_wiki_cli/services/drift_views.py)"]
    n8["_observe (src/llm_wiki_cli/services/drift_views.py)"]
    n9["discover_views (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_mapping.md"
    click n3 "../modules/drift_openapi.md"
    click n4 "../modules/drift_sections.md"
    click n5 "../modules/drift_sections.md"
    click n6 "../modules/drift_sections.md"
    click n7 "../modules/drift_views.md"
    click n8 "../modules/drift_views.md"
    click n9 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `accepted`, `changed_controls`, `proposed`, `root`, `sha`, `source_present`, `specs` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_resolve_graph` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_observe` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `_wiki_root` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `read_recorded_ownership` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_candidates` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_observe` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `discover_views` | type_reference | [drift_views](../modules/drift_views.md) | — |

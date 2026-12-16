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
    n1["_committed_wiki (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_resolve_graph (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n4["src/llm_wiki_cli/services/drift_mapping.py"]
    n5["_observe (src/llm_wiki_cli/services/drift_openapi.py)"]
    n6["project_sources (src/llm_wiki_cli/services/drift_projection.py)"]
    n7["_wiki_root (src/llm_wiki_cli/services/drift_sections.py)"]
    n8["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n9["read_recorded_ownership (src/llm_wiki_cli/services/drift_sections.py)"]
    n10["_index_retirements (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n11["_view_architecture (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n12["_view_contracts (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_dependencies.md"
    click n4 "../modules/drift_mapping.md"
    click n5 "../modules/drift_openapi.md"
    click n6 "../modules/drift_projection.md"
    click n7 "../modules/drift_sections.md"
    click n8 "../modules/drift_sections.md"
    click n9 "../modules/drift_sections.md"
    click n10 "../modules/drift_view_projection.md"
    click n11 "../modules/drift_view_projection.md"
    click n12 "../modules/drift_view_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `accepted`, `changed_controls`, `proposed`, `root`, `sha`, `source_present`, `specs` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_committed_wiki` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_resolve_graph` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_observe` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `project_sources` | type_reference | [drift_projection](../modules/drift_projection.md) | — |
| `_wiki_root` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `read_recorded_ownership` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_index_retirements` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |
| `_view_architecture` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |
| `_view_contracts` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |

> References: showing 12 of 20 logical references; 8 omitted by the 12-row generated summary limit.

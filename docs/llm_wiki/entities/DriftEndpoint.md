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
| `profile` | `str` | *required* | — |
| `helpers` | `Mapping[str, str]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftEndpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["build_callable_owners (src/llm_wiki_cli/services/drift_callables.py)"]
    n2["_committed_wiki (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n4["_resolve_graph (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n5["src/llm_wiki_cli/services/drift_dependents.py"]
    n6["build_effect_evidence (src/llm_wiki_cli/services/drift_effects.py)"]
    n7["_History.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n8["src/llm_wiki_cli/services/drift_mapping.py"]
    n9["_observe (src/llm_wiki_cli/services/drift_openapi.py)"]
    n10["project_sources (src/llm_wiki_cli/services/drift_projection.py)"]
    n11["_capture (src/llm_wiki_cli/services/drift_reachability.py)"]
    n12["_binding (src/llm_wiki_cli/services/drift_sections.py)"]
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
    click n1 "../modules/drift_callables.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_dependencies.md"
    click n5 "../modules/drift_dependents.md"
    click n6 "../modules/drift_effects.md"
    click n7 "../modules/drift_history.md"
    click n8 "../modules/drift_mapping.md"
    click n9 "../modules/drift_openapi.md"
    click n10 "../modules/drift_projection.md"
    click n11 "../modules/drift_reachability.md"
    click n12 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `accepted`, `changed_controls`, `helpers`, `profile`, `proposed`, `root`, `sha`, `source_present`, `specs` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_callable_owners` | type_reference | [drift_callables](../modules/drift_callables.md) | — |
| `_committed_wiki` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_resolve_graph` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `drift_dependents` | import | [drift_dependents](../modules/drift_dependents.md) | — |
| `build_effect_evidence` | type_reference | [drift_effects](../modules/drift_effects.md) | — |
| `_History.__init__` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_observe` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `project_sources` | type_reference | [drift_projection](../modules/drift_projection.md) | — |
| `_capture` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_binding` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

> References: showing 12 of 32 logical references; 20 omitted by the 12-row generated summary limit.

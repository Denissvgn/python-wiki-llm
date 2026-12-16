# DriftSnapshots

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:77`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DriftSnapshots` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base` | `DriftEndpoint` | *required* | — |
| `head` | `DriftEndpoint` | *required* | — |
| `policy_sha` | `str` | *required* | — |
| `policy` | `Mapping[str, bytes]` | *required* | — |
| `policy_digest` | `str` | *required* | — |
| `provider` | `str` | *required* | — |
| `helpers` | `Mapping[str, str]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftSnapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["compare_dependencies (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n2["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n3["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n4["compare_openapi (src/llm_wiki_cli/services/drift_openapi.py)"]
    n5["build_page_ownership (src/llm_wiki_cli/services/drift_owners.py)"]
    n6["compare_python (src/llm_wiki_cli/services/drift_python.py)"]
    n7["discover_flow_impact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n8["_capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n9["open_drift_snapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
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
    click n2 "../modules/drift_dependents.md"
    click n3 "../modules/drift_mapping.md"
    click n4 "../modules/drift_openapi.md"
    click n5 "../modules/drift_owners.md"
    click n6 "../modules/drift_python.md"
    click n7 "../modules/drift_reachability.md"
    click n8 "../modules/drift_snapshots.md"
    click n9 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `base`, `head`, `helpers`, `policy`, `policy_digest`, `policy_sha`, `provider` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `compare_dependencies` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `discover_dependents` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `compare_openapi` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `build_page_ownership` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `compare_python` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `discover_flow_impact` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_capture` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_capture` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `open_drift_snapshots` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |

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
    n2["_observe (src/llm_wiki_cli/services/drift_openapi.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_openapi.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `accepted`, `changed_controls`, `proposed`, `root`, `sha`, `source_present`, `specs` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_resolve_graph` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_observe` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |

# DriftSource

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:59`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DriftSource` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `snapshot` | `SourceSnapshot` | *required* | — |
| `inventory` | `InventoryResult` | *required* | — |
| `admission` | `Admission` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftSource (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_extract_symbol (src/llm_wiki_cli/services/drift_python.py)"]
    n2["_Module.capture (src/llm_wiki_cli/services/drift_python.py)"]
    n3["_module_changes (src/llm_wiki_cli/services/drift_python.py)"]
    n4["_capture (src/llm_wiki_cli/services/drift_reachability.py)"]
    n5["_scripts (src/llm_wiki_cli/services/drift_reachability.py)"]
    n6["_inventory (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_python.md"
    click n2 "../modules/drift_python.md"
    click n3 "../modules/drift_python.md"
    click n4 "../modules/drift_reachability.md"
    click n5 "../modules/drift_reachability.md"
    click n6 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `admission`, `inventory`, `snapshot` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_extract_symbol` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_Module.capture` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_module_changes` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_capture` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_scripts` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_inventory` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_inventory` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |

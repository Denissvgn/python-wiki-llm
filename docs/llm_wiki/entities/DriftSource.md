# DriftSource

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:68`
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
    n1["_reaches_wiki.#60;locals#62;.inputs (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_links (src/llm_wiki_cli/services/drift_dependents.py)"]
    n3["_python_gap (src/llm_wiki_cli/services/drift_dependents.py)"]
    n4["_selects_alike.#60;locals#62;.inputs (src/llm_wiki_cli/services/drift_mapping.py)"]
    n5["_capture_page_owners (src/llm_wiki_cli/services/drift_owners.py)"]
    n6["_generator_inventory (src/llm_wiki_cli/services/drift_owners.py)"]
    n7["sync_basis (src/llm_wiki_cli/services/drift_projection.py)"]
    n8["_extract_symbol (src/llm_wiki_cli/services/drift_python.py)"]
    n9["_Module.capture (src/llm_wiki_cli/services/drift_python.py)"]
    n10["_module_changes (src/llm_wiki_cli/services/drift_python.py)"]
    n11["_entry_roster (src/llm_wiki_cli/services/drift_reachability.py)"]
    n12["_scripts (src/llm_wiki_cli/services/drift_reachability.py)"]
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
    click n2 "../modules/drift_dependents.md"
    click n3 "../modules/drift_dependents.md"
    click n4 "../modules/drift_mapping.md"
    click n5 "../modules/drift_owners.md"
    click n6 "../modules/drift_owners.md"
    click n7 "../modules/drift_projection.md"
    click n8 "../modules/drift_python.md"
    click n9 "../modules/drift_python.md"
    click n10 "../modules/drift_python.md"
    click n11 "../modules/drift_reachability.md"
    click n12 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `admission`, `inventory`, `snapshot` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_reaches_wiki.<locals>.inputs` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_links` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `_python_gap` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `_selects_alike.<locals>.inputs` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_capture_page_owners` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `_generator_inventory` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `sync_basis` | type_reference | [drift_projection](../modules/drift_projection.md) | — |
| `_extract_symbol` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_Module.capture` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_module_changes` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_entry_roster` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_scripts` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.

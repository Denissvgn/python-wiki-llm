# DriftSnapshotError

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:53`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

## Description

Missing, unsafe or unverifiable input. No comparison can be certified.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftSnapshotError (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["ValueError"]
    n2["DriftInputError (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n3["_trusted_helpers (src/llm_wiki_cli/services/drift_check.py)"]
    n4["_capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n5["_checked_inputs (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n6["_endpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n7["_ExtractorHost.run (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n8["_inventory (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n9["_NodeRuntime.capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n10["_Objects.__init__ (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n11["_Objects._git (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n12["_Objects.read (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n13["_Objects.tree (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n14["_validate_helper (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n0 --> n1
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
    n13 --> n0
    n14 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n2 "../modules/drift_snapshots.md"
    click n3 "../modules/drift_check.md"
    click n4 "../modules/drift_snapshots.md"
    click n5 "../modules/drift_snapshots.md"
    click n6 "../modules/drift_snapshots.md"
    click n7 "../modules/drift_snapshots.md"
    click n8 "../modules/drift_snapshots.md"
    click n9 "../modules/drift_snapshots.md"
    click n10 "../modules/drift_snapshots.md"
    click n11 "../modules/drift_snapshots.md"
    click n12 "../modules/drift_snapshots.md"
    click n13 "../modules/drift_snapshots.md"
    click n14 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |
| Subclass | `DriftInputError` | [drift_snapshots](../modules/drift_snapshots.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_trusted_helpers` | call | [drift_check](../modules/drift_check.md) | 2 |
| `_capture` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_checked_inputs` | call | [drift_snapshots](../modules/drift_snapshots.md) | 3 |
| `_endpoint` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_ExtractorHost.run` | call | [drift_snapshots](../modules/drift_snapshots.md) | 2 |
| `_inventory` | call | [drift_snapshots](../modules/drift_snapshots.md) | 3 |
| `_NodeRuntime.capture` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_Objects.__init__` | call | [drift_snapshots](../modules/drift_snapshots.md) | 3 |
| `_Objects._git` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_Objects.read` | call | [drift_snapshots](../modules/drift_snapshots.md) | 5 |
| `_Objects.tree` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_validate_helper` | call | [drift_snapshots](../modules/drift_snapshots.md) | 2 |

> References: showing 12 of 20 logical references; 8 omitted by the 12-row generated summary limit.

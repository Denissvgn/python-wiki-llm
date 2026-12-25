# CaptureBudget

**Location:** `src/llm_wiki_cli/services/drift_admission.py:115`
**Kind:** Class
**Bases:** —
**Module:** [drift_admission](../modules/drift_admission.md)

## Description

Charge all Git reads, preparation and repeated helper runs to one deadline.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(seconds: float \| None)` | — | — |
| `remaining` | `() -> float` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CaptureBudget (src/llm_wiki_cli/services/drift_admission.py)"]
    n1["ExtractionPlan.__init__ (src/llm_wiki_cli/services/drift_admission.py)"]
    n2["_capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n3["_inventory (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n4["open_drift_snapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n5["read_commit_entries (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_admission.md"
    click n1 "../modules/drift_admission.md"
    click n2 "../modules/drift_snapshots.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/drift_snapshots.md"
    click n5 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_admission](../modules/drift_admission.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ExtractionPlan.__init__` | type_reference | [drift_admission](../modules/drift_admission.md) | — |
| `_capture` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `_inventory` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `open_drift_snapshots` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `read_commit_entries` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |

# ExtractionPlan

**Location:** `src/llm_wiki_cli/services/drift_admission.py:267`
**Kind:** Class
**Bases:** —
**Module:** [drift_admission](../modules/drift_admission.md)

## Description

Compare actual invocations and per-path diagnostics with the cold plan.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(snapshot: SourceSnapshot, helpers, budget: CaptureBudget)` | — | — |
| `run` | `(host, language: str, args: list[str], options: dict)` | — | Check the exact batch before launching a previously verified helper. |
| `_outcome` | `(result, language, path, batch, count) -> PathOutcome` | — | — |
| `reconcile` | `(result: InventoryResult) -> tuple[InventoryResult, Admission]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ExtractionPlan (src/llm_wiki_cli/services/drift_admission.py)"]
    n1["_inventory (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1 --> n0
    click n0 "../modules/drift_admission.md"
    click n1 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_admission](../modules/drift_admission.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_inventory` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |

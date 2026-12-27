# PathOutcome

**Location:** `src/llm_wiki_cli/services/drift_admission.py:45`
**Kind:** Class
**Bases:** —
**Module:** [drift_admission](../modules/drift_admission.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `PathOutcome` in `src/llm_wiki_cli/services/drift_admission.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `language` | `str` | *required* | — |
| `state` | `str` | *required* | — |
| `batch` | `int \| None` | `None` | — |
| `reason` | `str \| None` | `None` | — |
| `recovery` | `str \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `complete` | `() -> bool` | `@property` | — |
| `supported` | `() -> bool` | `@property` | — |
| `left_out` | `() -> bool` | `@property` | The generator writes no page for this file, whoever runs it. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PathOutcome (src/llm_wiki_cli/services/drift_admission.py)"]
    n1["ExtractionPlan._outcome (src/llm_wiki_cli/services/drift_admission.py)"]
    n2["ExtractionPlan.reconcile (src/llm_wiki_cli/services/drift_admission.py)"]
    n3["spec_outcomes (src/llm_wiki_cli/services/drift_admission.py)"]
    n4["compare_python (src/llm_wiki_cli/services/drift_python.py)"]
    n5["src/llm_wiki_cli/services/drift_snapshots.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_admission.md"
    click n1 "../modules/drift_admission.md"
    click n2 "../modules/drift_admission.md"
    click n3 "../modules/drift_admission.md"
    click n4 "../modules/drift_python.md"
    click n5 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_admission](../modules/drift_admission.md) | 3 | `batch`, `language`, `reason`, `recovery`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ExtractionPlan._outcome` | call | [drift_admission](../modules/drift_admission.md) | 1 |
| `ExtractionPlan._outcome` | type_reference | [drift_admission](../modules/drift_admission.md) | — |
| `ExtractionPlan.reconcile` | call | [drift_admission](../modules/drift_admission.md) | 2 |
| `spec_outcomes` | call | [drift_admission](../modules/drift_admission.md) | 3 |
| `spec_outcomes` | type_reference | [drift_admission](../modules/drift_admission.md) | — |
| `compare_python` | call | [drift_python](../modules/drift_python.md) | 1 |
| `drift_snapshots` | import | [drift_snapshots](../modules/drift_snapshots.md) | — |

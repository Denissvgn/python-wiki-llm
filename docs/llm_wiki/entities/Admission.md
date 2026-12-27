# Admission

**Location:** `src/llm_wiki_cli/services/drift_admission.py:55`
**Kind:** Class
**Bases:** —
**Module:** [drift_admission](../modules/drift_admission.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One outcome for every requested path, including every absent response.

No extractor reads an unsupported language and no generated page describes
it. Such a file keeps its outcome, but the comparison lacks nothing.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `paths` | `Mapping[str, PathOutcome]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `complete` | `() -> bool` | `@property` | — |
| `unsupported` | `() -> frozenset[str]` | `@property` | — |
| `_requests` | `(scope, languages)` | — | — |
| `collectors` | `(*, scope: str, languages: Iterable[str] \| None = None) -> list[Collector]` | — | The roster depends only on source selection, independent of responses. |
| `evidence` | `(rule: str, *, scope: str, languages: Iterable[str] \| None = None) -> list[dict]` | — | — |
| `language_evidence` | `(rule: str, *, scope: str) -> tuple[Collector, dict]` | — | Name the files that no extractor reads in a single row. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Admission (src/llm_wiki_cli/services/drift_admission.py)"]
    n1["ExtractionPlan.reconcile (src/llm_wiki_cli/services/drift_admission.py)"]
    n2["compare_python (src/llm_wiki_cli/services/drift_python.py)"]
    n3["src/llm_wiki_cli/services/drift_snapshots.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_admission.md"
    click n1 "../modules/drift_admission.md"
    click n2 "../modules/drift_python.md"
    click n3 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_admission](../modules/drift_admission.md) | 6 | `paths` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ExtractionPlan.reconcile` | call | [drift_admission](../modules/drift_admission.md) | 1 |
| `ExtractionPlan.reconcile` | type_reference | [drift_admission](../modules/drift_admission.md) | — |
| `compare_python` | call | [drift_python](../modules/drift_python.md) | 1 |
| `drift_snapshots` | import | [drift_snapshots](../modules/drift_snapshots.md) | — |

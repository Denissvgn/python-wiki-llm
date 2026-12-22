# Collector

**Location:** `src/llm_wiki_cli/services/drift_evidence.py:23`
**Kind:** Class
**Bases:** —
**Module:** [drift_evidence](../modules/drift_evidence.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One expected stage and stable input within a rule, including its bounds.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `origin` | `str` | *required* | — |
| `source` | `str` | *required* | — |
| `requested` | `int \| None` | `None` | — |
| `effective` | `int \| None` | `None` | — |
| `applicable` | `bool` | `True` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `plan` | `() -> dict` | — | — |
| `row` | `(rule: str, *, observed: int \| None, emitted: int, reason: str \| None = None, recovery: str \| None = None, continuation: str \| None = None) -> dict` | — | Count only this stage's input and output, including interrupted work. |
| `unavailable` | `(rule: str, reason: str, recovery: str) -> dict` | — | — |
| `exhausted` | `(rule: str, *, emitted: int, observed: int \| None = None, continuation: str \| None = None) -> dict` | — | Report interruption on the affected stage, even without a known tail size. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Collector (src/llm_wiki_cli/services/drift_evidence.py)"]
    n1["Admission._requests (src/llm_wiki_cli/services/drift_admission.py)"]
    n2["Admission.collectors (src/llm_wiki_cli/services/drift_admission.py)"]
    n3["_gap (src/llm_wiki_cli/services/drift_check.py)"]
    n4["_local_policy (src/llm_wiki_cli/services/drift_check.py)"]
    n5["_preview_inputs (src/llm_wiki_cli/services/drift_check.py)"]
    n6["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n7["_manifest_row (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n8["_request (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n9["_resolve_graph (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n10["_inheritance (src/llm_wiki_cli/services/drift_dependents.py)"]
    n11["_links (src/llm_wiki_cli/services/drift_dependents.py)"]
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
    click n0 "../modules/drift_evidence.md"
    click n1 "../modules/drift_admission.md"
    click n2 "../modules/drift_admission.md"
    click n3 "../modules/drift_check.md"
    click n4 "../modules/drift_check.md"
    click n5 "../modules/drift_check.md"
    click n6 "../modules/drift_content.md"
    click n7 "../modules/drift_dependencies.md"
    click n8 "../modules/drift_dependencies.md"
    click n9 "../modules/drift_dependencies.md"
    click n10 "../modules/drift_dependents.md"
    click n11 "../modules/drift_dependents.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_evidence](../modules/drift_evidence.md) | 4 | `applicable`, `effective`, `origin`, `requested`, `source` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Admission._requests` | call | [drift_admission](../modules/drift_admission.md) | 2 |
| `Admission.collectors` | type_reference | [drift_admission](../modules/drift_admission.md) | — |
| `_gap` | call | [drift_check](../modules/drift_check.md) | 1 |
| `_local_policy` | call | [drift_check](../modules/drift_check.md) | 1 |
| `_preview_inputs` | call | [drift_check](../modules/drift_check.md) | 1 |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_manifest_row` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_request` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `_request` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_resolve_graph` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_inheritance` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `_links` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |

> References: showing 12 of 46 logical references; 34 omitted by the 12-row generated summary limit.

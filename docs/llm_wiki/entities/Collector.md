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
    n1["call_collector (src/llm_wiki_cli/services/drift_evidence.py)"]
    n2["call_evidence (src/llm_wiki_cli/services/drift_evidence.py)"]
    n3["discovery_evidence (src/llm_wiki_cli/services/drift_evidence.py)"]
    n4["effect_collectors (src/llm_wiki_cli/services/drift_evidence.py)"]
    n5["effect_evidence (src/llm_wiki_cli/services/drift_evidence.py)"]
    n6["lookup_evidence (src/llm_wiki_cli/services/drift_evidence.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/drift_evidence.md"
    click n1 "../modules/drift_evidence.md"
    click n2 "../modules/drift_evidence.md"
    click n3 "../modules/drift_evidence.md"
    click n4 "../modules/drift_evidence.md"
    click n5 "../modules/drift_evidence.md"
    click n6 "../modules/drift_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_evidence](../modules/drift_evidence.md) | 4 | `applicable`, `effective`, `origin`, `requested`, `source` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `call_collector` | call | [drift_evidence](../modules/drift_evidence.md) | 1 |
| `call_collector` | type_reference | [drift_evidence](../modules/drift_evidence.md) | — |
| `call_evidence` | type_reference | [drift_evidence](../modules/drift_evidence.md) | — |
| `discovery_evidence` | type_reference | [drift_evidence](../modules/drift_evidence.md) | — |
| `effect_collectors` | call | [drift_evidence](../modules/drift_evidence.md) | 1 |
| `effect_collectors` | type_reference | [drift_evidence](../modules/drift_evidence.md) | — |
| `effect_evidence` | type_reference | [drift_evidence](../modules/drift_evidence.md) | — |
| `lookup_evidence` | type_reference | [drift_evidence](../modules/drift_evidence.md) | — |

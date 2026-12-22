# _CapturedAnalysis

**Location:** `src/llm_wiki_cli/services/analysis_capture.py:22`
**Kind:** Class
**Bases:** `FrozenDict`
**Module:** [analysis_capture](../modules/analysis_capture.md)

## Description

_Auto-generated from `_CapturedAnalysis` in `src/llm_wiki_cli/services/analysis_capture.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `_diagnostics` | `dict \| None` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(values, token, diagnostics = None)` | — | — |
| `__setattr__` | `(name, value)` | — | — |
| `__deepcopy__` | `(memo)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_CapturedAnalysis (src/llm_wiki_cli/services/analysis_capture.py)"]
    n1["FrozenDict (src/llm_wiki_engine/immutable.py)"]
    n2["_issued (src/llm_wiki_cli/services/analysis_capture.py)"]
    n3["src/llm_wiki_cli/services/flow_inspection.py"]
    n4["src/llm_wiki_cli/services/python_implementation.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/analysis_capture.md"
    click n1 "../modules/immutable.md"
    click n2 "../modules/analysis_capture.md"
    click n3 "../modules/flow_inspection.md"
    click n4 "../modules/python_implementation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [analysis_capture](../modules/analysis_capture.md) | 3 | `_diagnostics` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `FrozenDict` | [immutable](../modules/immutable.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_issued` | call | [analysis_capture](../modules/analysis_capture.md) | 1 |
| `flow_inspection` | import | [flow_inspection](../modules/flow_inspection.md) | — |
| `python_implementation` | import | [python_implementation](../modules/python_implementation.md) | — |

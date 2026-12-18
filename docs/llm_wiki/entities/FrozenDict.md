# FrozenDict

**Location:** `src/llm_wiki_engine/immutable.py:17`
**Kind:** Class
**Bases:** `dict`
**Module:** [immutable](../modules/immutable.md)

## Description

_Auto-generated from `FrozenDict` in `src/llm_wiki_engine/immutable.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__deepcopy__` | `(memo)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FrozenDict (src/llm_wiki_engine/immutable.py)"]
    n1["dict"]
    n2["_CapturedAnalysis (src/llm_wiki_cli/services/analysis_capture.py)"]
    n3["src/llm_wiki_cli/services/analysis_capture.py"]
    n4["freeze (src/llm_wiki_engine/immutable.py)"]
    n5["src/llm_wiki_engine/implementation_summary.py"]
    n6["src/llm_wiki_engine/knowledge_model.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/immutable.md"
    click n2 "../modules/analysis_capture.md"
    click n3 "../modules/analysis_capture.md"
    click n4 "../modules/immutable.md"
    click n5 "../modules/implementation_summary.md"
    click n6 "../modules/knowledge_model.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [immutable](../modules/immutable.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `dict` | — |
| Subclass | `_CapturedAnalysis` | [analysis_capture](../modules/analysis_capture.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `analysis_capture` | import | [analysis_capture](../modules/analysis_capture.md) | — |
| `freeze` | call | [immutable](../modules/immutable.md) | 1 |
| `implementation_summary` | import | [implementation_summary](../modules/implementation_summary.md) | — |
| `knowledge_model` | import | [knowledge_model](../modules/knowledge_model.md) | — |

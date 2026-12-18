# DataFlowAnalysisContext

**Location:** `src/llm_wiki_cli/services/data_flow.py:201`
**Kind:** Class
**Bases:** —
**Module:** [data_flow](../modules/data_flow.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Precomputed indexes shared by all data-flow analyses in one run.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `callable_index` | `dict[tuple[str \| None, str \| None], dict]` | *required* | — |
| `incoming_edges` | `dict[tuple, tuple[dict, ...]]` | *required* | — |
| `data_effect_coverage` | `dict[tuple[str, str], dict[str, dict]] \| None` | `field(default=None)` | — |
| `detailed_incoming_edges` | `dict[tuple, tuple[dict, ...]] \| None` | `None` | — |
| `initializer_targets` | `dict[tuple[str, str], str]` | `field(default_factory=dict)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `effect_owner` | `(step: Mapping) -> tuple[str \| None, str \| None]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DataFlowAnalysisContext (src/llm_wiki_cli/services/data_flow.py)"]
    n1["_analysis_summary (src/llm_wiki_cli/services/data_flow.py)"]
    n2["_detailed_context (src/llm_wiki_cli/services/data_flow.py)"]
    n3["_raw_effects (src/llm_wiki_cli/services/data_flow.py)"]
    n4["_step_analysis (src/llm_wiki_cli/services/data_flow.py)"]
    n5["_step_summary (src/llm_wiki_cli/services/data_flow.py)"]
    n6["analyze_data_flow (src/llm_wiki_cli/services/data_flow.py)"]
    n7["analyze_data_flow_detailed (src/llm_wiki_cli/services/data_flow.py)"]
    n8["build_data_flow_context (src/llm_wiki_cli/services/data_flow.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/data_flow.md"
    click n1 "../modules/data_flow.md"
    click n2 "../modules/data_flow.md"
    click n3 "../modules/data_flow.md"
    click n4 "../modules/data_flow.md"
    click n5 "../modules/data_flow.md"
    click n6 "../modules/data_flow.md"
    click n7 "../modules/data_flow.md"
    click n8 "../modules/data_flow.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [data_flow](../modules/data_flow.md) | 1 | `callable_index`, `data_effect_coverage`, `detailed_incoming_edges`, `incoming_edges`, `initializer_targets` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_analysis_summary` | type_reference | [data_flow](../modules/data_flow.md) | — |
| `_detailed_context` | call | [data_flow](../modules/data_flow.md) | 1 |
| `_detailed_context` | type_reference | [data_flow](../modules/data_flow.md) | — |
| `_raw_effects` | type_reference | [data_flow](../modules/data_flow.md) | — |
| `_step_analysis` | type_reference | [data_flow](../modules/data_flow.md) | — |
| `_step_summary` | type_reference | [data_flow](../modules/data_flow.md) | — |
| `analyze_data_flow` | type_reference | [data_flow](../modules/data_flow.md) | — |
| `analyze_data_flow_detailed` | type_reference | [data_flow](../modules/data_flow.md) | — |
| `build_data_flow_context` | call | [data_flow](../modules/data_flow.md) | 1 |
| `build_data_flow_context` | type_reference | [data_flow](../modules/data_flow.md) | — |

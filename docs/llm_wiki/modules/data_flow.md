# data_flow Module

**Path:** `src/llm_wiki_cli/services/data_flow.py`

## Description

Static data-flow summaries for generated user-flow pages.

The analyzer combines the deep inventory effect metadata, resolved call edges,
and an already-built user flow. It performs no I/O and intentionally reports
bounded static observations rather than runtime guarantees.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict`, `deque` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_cli.extractors.python_bindings` | `valid_python_constructor_facts` |
| `llm_wiki_engine.validation` | `positive_int_or_none` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/extractors/python_bindings.py"]
    n1["src/llm_wiki_cli/services/bootstrap_runtime.py"]
    n2["src/llm_wiki_cli/services/data_flow.py"]
    n3["src/llm_wiki_cli/services/documentation_native.py"]
    n4["src/llm_wiki_cli/services/drift_effects.py"]
    n5["src/llm_wiki_cli/services/drift_evidence.py"]
    n6["src/llm_wiki_cli/services/extraction_service.py"]
    n7["src/llm_wiki_cli/services/flow_followup.py"]
    n8["src/llm_wiki_cli/services/lint_service.py"]
    n9["src/llm_wiki_cli/services/python_observations.py"]
    n10["src/llm_wiki_cli/services/sync_runtime.py"]
    n11["src/llm_wiki_engine/validation.py"]
    n1 --> n2
    n1 --> n6
    n1 --> n11
    n2 --> n0
    n2 --> n11
    n3 --> n1
    n3 --> n2
    n3 --> n6
    n3 --> n11
    n4 --> n2
    n4 --> n9
    n5 --> n2
    n5 --> n9
    n6 --> n0
    n6 --> n2
    n6 --> n9
    n6 --> n11
    n7 --> n2
    n7 --> n11
    n8 --> n1
    n8 --> n2
    n8 --> n6
    n8 --> n7
    n8 --> n11
    n9 --> n2
    n10 --> n1
    n10 --> n2
    n10 --> n6
    n10 --> n8
    n10 --> n11
    click n0 "../modules/python_bindings.md"
    click n1 "../modules/bootstrap_runtime.md"
    click n2 "../modules/data_flow.md"
    click n3 "../modules/documentation_native.md"
    click n4 "../modules/drift_effects.md"
    click n5 "../modules/drift_evidence.md"
    click n6 "../modules/extraction_service.md"
    click n7 "../modules/flow_followup.md"
    click n8 "../modules/lint_service.md"
    click n9 "../modules/python_observations.md"
    click n10 "../modules/sync_runtime.md"
    click n11 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [bootstrap_runtime](../modules/bootstrap_runtime.md) |
| Inbound | [documentation_native](../modules/documentation_native.md) |
| Inbound | [drift_effects](../modules/drift_effects.md) |
| Inbound | [drift_evidence](../modules/drift_evidence.md) |
| Inbound | [extraction_service](../modules/extraction_service.md) |
| Inbound | [flow_followup](../modules/flow_followup.md) |
| Inbound | [lint_service](../modules/lint_service.md) |
| Inbound | [python_observations](../modules/python_observations.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Outbound | [python_bindings](../modules/python_bindings.md) |
| Outbound | [validation](../modules/validation.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DataFlowAnalysisContext](../entities/DataFlowAnalysisContext.md) | 201 | — | Precomputed indexes shared by all data-flow analyses in one run. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `data_flow_effective_limits` | `(*, flow_depth: int, flow_limit: int = DEFAULT_DATA_FLOW_DETAILS_FLOW_LIMIT) -> dict[str, int]` | — | Return the public static-analysis limits used by detailed flow output. |
| `_iter_callables` | `(inventory: dict) -> Iterable[tuple[str, str, dict]]` | — | — |
| `_callable_index` | `(inventory: dict) -> dict[tuple[str \| None, str \| None], dict]` | — | — |
| `_initializer_targets` | `(inventory: dict, observations: Mapping \| None) -> dict[tuple[str, str], str]` | — | Bind class calls to captured initializer bodies without changing the trace. |
| `_incoming_edge_queues` | `(edges: list[dict]) -> dict[tuple, tuple[dict, ...]]` | — | — |
| `_coverage_count` | `(value: object, field_name: str) -> int` | — | — |
| `_effect_counts` | `(raw_record: object, kind_field: str) -> dict` | — | — |
| `_data_effect_coverage_index` | `(observations: Mapping \| None) -> dict[tuple[str, str], dict[str, dict]] \| None` | — | — |
| `build_data_flow_context` | `(inventory: dict, edges: list[dict], *, data_effect_observations: Mapping \| None = None, include_detailed: bool = False) -> DataFlowAnalysisContext` | — | Build reusable indexes for analyzing one or more user flows. |
| `_effect_list` | `(effects: dict, key: str) -> list[dict]` | — | — |
| `_expr_text` | `(expr: dict) -> str` | — | — |
| `_call_args` | `(call: dict \| None) -> list[str]` | — | — |
| `_call_target` | `(call: dict \| None, edge: dict) -> str` | — | — |
| `_target_matches` | `(call: dict, edge: dict) -> bool` | — | — |
| `_find_call` | `(edge: dict, index: dict[tuple[str \| None, str \| None], dict]) -> dict \| None` | — | — |
| `_call_label` | `(edge: dict, call: dict \| None) -> tuple[str, list[str]]` | — | — |
| `_step_summary` | `(step: dict, context: DataFlowAnalysisContext, step_index: int) -> dict` | — | — |
| `_step_analysis` | `(step: Mapping, context: DataFlowAnalysisContext) -> dict` | — | — |
| `_analysis_summary` | `(steps: Iterable[Mapping], context: DataFlowAnalysisContext) -> dict` | — | — |
| `_boundary_rows` | `(step_summary: dict) -> list[dict]` | — | — |
| `_edge_is_explained_by_boundary` | `(edge: dict, boundaries: list[dict]) -> bool` | — | — |
| `_should_report_gap` | `(edge: dict, boundaries: list[dict]) -> bool` | — | — |
| `_add_gap` | `(gaps: list[dict], *, kind: str, step: str, target: str, line: int) -> None` | — | — |
| `_legacy_edge_for_step` | `(step: dict, incoming: dict[tuple, tuple[dict, ...]], incoming_offsets: dict[tuple, int]) -> dict \| None` | — | — |
| `_parent_step_for_depth` | `(stack: dict[int, int], depth: int) -> int \| None` | — | — |
| `analyze_data_flow` | `(inventory: dict, flow: dict, edges: list[dict], *, context: DataFlowAnalysisContext \| None = None) -> dict` | — | Return a bounded static data-flow summary for one built user flow. |
| `_edge_sort_key` | `(edge: Mapping) -> tuple` | — | — |
| `_detailed_context` | `(inventory: dict, edges: list[dict], context: DataFlowAnalysisContext \| None, data_effect_observations: Mapping \| None) -> DataFlowAnalysisContext` | — | — |
| `_flow_edge_observations` | `(flow: Mapping, incoming: dict[tuple, tuple[dict, ...]]) -> list[tuple[int, dict, int \| None]]` | — | — |
| `_raw_effects` | `(steps: Iterable[Mapping], context: DataFlowAnalysisContext) -> tuple[dict[str, int], bool, set[str]]` | — | — |
| `_emitted_effects` | `(steps: Iterable[Mapping]) -> dict[str, int]` | — | — |
| `_positive_source_line` | `(value: object) -> int \| None` | — | — |
| `_normalize_detailed_value` | `(value: object, *, key: str \| None = None) -> object` | — | — |
| `_coverage_record` | `(observed: int, emitted: int, limit: int \| None, limitations: Iterable[str]) -> dict` | — | — |
| `_flow_step_observed_count` | `(flow: Mapping, emitted: int) -> int` | — | — |
| `_unbounded_gap_observations` | `(flow: Mapping, edge_observations: Iterable[tuple[int, dict, int \| None]], emitted_boundaries: list[dict]) -> list[dict]` | — | — |
| `analyze_data_flow_detailed` | `(inventory: dict, flow: dict, edges: list[dict], *, context: DataFlowAnalysisContext \| None = None, data_effect_observations: Mapping \| None = None) -> dict` | — | Return the legacy bounded analysis plus exact, versioned coverage. |

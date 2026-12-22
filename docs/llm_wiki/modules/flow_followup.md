# flow_followup Module

**Path:** `src/llm_wiki_cli/services/flow_followup.py`

## Description

Bounded, source-bound navigation over an already captured static call graph.

Legacy offsets page one deterministic trace. A depth frontier narrows to a
new exact root in the same graph. An explicit inspection job uses a separate
index and traversal. Neither operation executes source or changes generation.

## Imports

| Source | Symbols |
|--------|---------|
| `.data_flow` | `_STEP_LIMIT` |
| `.documentation_queries` | `DocumentationQueryError` |
| `.entrypoints` | `DEFAULT_FLOW_DEPTH`, `_build_adjacency`, `_flow_step_from_edge`, `_iter_callables` |
| `.flow_inspection` | `FlowInspectionJob` |
| `.source_snapshot` | `SourceSnapshot` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterator`, `Mapping` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `llm_wiki_engine.validation` | `require_portable_relative_path` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/api.py"]
    n1["src/llm_wiki_cli/services/data_flow.py"]
    n2["src/llm_wiki_cli/services/documentation_queries.py"]
    n3["src/llm_wiki_cli/services/entrypoints.py"]
    n4["src/llm_wiki_cli/services/flow_followup.py"]
    n5["src/llm_wiki_cli/services/flow_inspection.py"]
    n6["src/llm_wiki_cli/services/lint_service.py"]
    n7["src/llm_wiki_cli/services/source_snapshot.py"]
    n8["src/llm_wiki_engine/validation.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n1 --> n8
    n2 --> n4
    n2 --> n5
    n2 --> n7
    n2 --> n8
    n3 --> n7
    n3 --> n8
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n7
    n4 --> n8
    n5 --> n3
    n5 --> n4
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n7
    n6 --> n8
    n7 --> n8
    click n0 "../modules/api.md"
    click n1 "../modules/data_flow.md"
    click n2 "../modules/documentation_queries.md"
    click n3 "../modules/entrypoints.md"
    click n4 "../modules/flow_followup.md"
    click n5 "../modules/flow_inspection.md"
    click n6 "../modules/lint_service.md"
    click n7 "../modules/source_snapshot.md"
    click n8 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [api](../modules/api.md) |
| Inbound | [documentation_queries](../modules/documentation_queries.md) |
| Inbound | [flow_inspection](../modules/flow_inspection.md) |
| Inbound | [lint_service](../modules/lint_service.md) |
| Outbound | [data_flow](../modules/data_flow.md) |
| Outbound | [documentation_queries](../modules/documentation_queries.md) |
| Outbound | [entrypoints](../modules/entrypoints.md) |
| Outbound | [flow_inspection](../modules/flow_inspection.md) |
| Outbound | [source_snapshot](../modules/source_snapshot.md) |
| Outbound | [validation](../modules/validation.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_portable_file` | `(value: str) -> str` | — | Keep the shared path adapter separate from flow request semantics. |
| `validate_request` | `(value: object, basis: object = None, offset: object = 0) -> tuple[str, str]` | — | Validate before any workspace access, including exact portable identity. |
| `_capture_inputs` | `(inventory: dict, edges: list[dict], receipt: object, query_binding: Mapping \| None) -> dict \| None` | — | Share the exact source and producer commitments across both contracts. |
| `inspection_job` | `(inventory: dict, edges: list[dict], receipt: object, *, query_binding: Mapping \| None, profile, limit: int)` | — | Opt in to independent captured-graph inspection for this job only. |
| `_binding` | `(inventory: dict, edges: list[dict], receipt: object, query_binding: Mapping \| None, limit: int) -> tuple[str \| None, int, int]` | — | — |
| `_walk` | `(start: tuple, adjacency: dict, depth_limit: int \| None, work: dict) -> Iterator[tuple[dict, int]]` | — | Visit each internal node once, keeping only the active iterator stack. |
| `_request` | `(value: str, basis: str, *, offset: int = 0, limit: int = _STEP_LIMIT) -> dict` | — | — |
| `_unavailable` | `(reason: str) -> dict` | — | — |
| `segment` | `(inventory: dict, edges: list[dict], receipt: object, value: str, *, limit: int, basis: str \| None = None, offset: int = 0, query_binding: Mapping \| None = None) -> dict[str, Any]` | — | — |

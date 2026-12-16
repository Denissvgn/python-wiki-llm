# build_context

**Entry point:** `build_context` (`api`)
**Source:** [api](../modules/api.md)
**Modules touched:** [analysis_compatibility](../modules/analysis_compatibility.md), [api](../modules/api.md), [common](../modules/common.md), [context_packet_builder](../modules/context_packet_builder.md), and 50 more

**Complete modules touched:**

- [analysis_compatibility](../modules/analysis_compatibility.md)
- [api](../modules/api.md)
- [common](../modules/common.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [context_service](../modules/context_service.md)
- [data_flow](../modules/data_flow.md)
- [dependency_versions](../modules/dependency_versions.md)
- [documentation_queries](../modules/documentation_queries.md)
- [domain_pack](../modules/domain_pack.md)
- [engine_events](../modules/engine_events.md)
- [entrypoints](../modules/entrypoints.md)
- [extraction_service](../modules/extraction_service.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [gitignore](../modules/gitignore.md)
- [host](../modules/host.md)
- [implementation_evidence](../modules/implementation_evidence.md)
- [implementation_summary](../modules/implementation_summary.md)
- [imports](../modules/imports.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [io](../modules/io.md)
- [knowledge_consumption](../modules/knowledge_consumption.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_freshness](../modules/knowledge_freshness.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_observability](../modules/knowledge_observability.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_verification](../modules/knowledge_verification.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_state](../modules/maintenance_state.md)
- [maintenance_status](../modules/maintenance_status.md)
- [manifest_storage](../modules/manifest_storage.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [path_policy](../modules/path_policy.md)
- [plugins](../modules/plugins.md)
- [python_bindings](../modules/python_bindings.md)
- [python_calls](../modules/python_calls.md)
- [python_implementation](../modules/python_implementation.md)
- [python_imports](../modules/python_imports.md)
- [query_request_format](../modules/query_request_format.md)
- [services_dependencies](../modules/services_dependencies.md)
- [source_retirement](../modules/source_retirement.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_surface](../modules/wiki_surface.md)
- [wiki_surface_index](../modules/wiki_surface_index.md)
- [yaml_formats](../modules/yaml_formats.md)
- [yaml_syntax](../modules/yaml_syntax.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as build_context
    participant p1 as _normalize_optional_knowledge_mode
    participant p2 as _validate_protocol_request
    participant p3 as _build_context
    participant p4 as _raise_required_knowledge_api_error
    participant p5 as _render_markdown
    participant p6 as _normalise_focus
    participant p7 as _caused_by
    participant p8 as WorkspaceStateError
    participant p9 as _path_error_field
    participant p10 as InvalidRequestError
    participant p11 as _wiki_path_policy_details
    participant p12 as _build_context_impl
    participant p13 as _validate_protocol_request_impl
    participant p14 as _typed_graph_page_badge
    participant p15 as validate_source_root
    participant p16 as resolve_source_selection
    participant p17 as capture_source_selection_inputs
    participant p18 as validate_live_query_source_selection
    participant p19 as validate_budget_request
    participant p20 as build_source_snapshot
    participant p21 as retained_empty_module_paths_from_wiki
    participant p22 as _normalise_protocol_focus
    participant p23 as _normalise_protocol_filters
    participant p24 as _apply_protocol_filters
    participant p25 as _capture_protocol_enrichment_session
    participant p26 as _context_freshness_rank_by_source
    participant p27 as _context_enrichment_from_session
    participant p28 as _emit_context_warnings
    participant p29 as str (src/llm_wiki_cli/api.py:build_context)
    participant p30 as validated.get
    p0->>p1: _normalize_optional_knowledge_mode
    p0->>p2: _validate_protocol_request
    p0->>p3: _build_context
    p0->>p4: _raise_required_knowledge_api_error
    p0->>p5: _render_markdown
    p0->>p6: _normalise_focus
    p0->>p7: _caused_by
    p0->>p8: WorkspaceStateError
    p0->>p9: _path_error_field
    p0->>p10: InvalidRequestError
    p0->>p11: _wiki_path_policy_details
    p3->>p12: _build_context_impl
    p2->>p13: _validate_protocol_request_impl
    p5->>p14: _typed_graph_page_badge
    p12->>p15: validate_source_root
    p12->>p16: resolve_source_selection
    p12->>p17: capture_source_selection_inputs
    p12->>p18: validate_live_query_source_selection
    p13->>p19: validate_budget_request
    p12->>p20: build_source_snapshot
    p12->>p21: retained_empty_module_paths_from_wiki
    p13->>p22: _normalise_protocol_focus
    p13->>p23: _normalise_protocol_filters
    p12->>p24: _apply_protocol_filters
    p12->>p25: _capture_protocol_enrichment_session
    p12->>p26: _context_freshness_rank_by_source
    p12->>p27: _context_enrichment_from_session
    p12->>p28: _emit_context_warnings
    p0-->>p29: str (src/llm_wiki_cli/api.py:build_context)(exc)
    p0-->>p30: validated.get(KNOWLEDGE_MODE_REQUEST_FIELD)
```

> Call sequence diagram shows 30 of 2234 interactions; 2204 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 734 (733 omitted); unresolved 1 of 823 (822 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/api.py:_normalise_focus` | 2 | - | external | 2 |
| `src/llm_wiki_cli/api.py:_normalize_optional_knowledge_mode` | 5 | - | external | 3 |
| `src/llm_wiki_cli/api.py:_normalize_optional_knowledge_mode` | 5 | - | unresolved | 1 |
| `src/llm_wiki_cli/api.py:_normalize_optional_knowledge_mode` | 5 | [src/llm_wiki_cli/api.py](../modules/api.md) | internal | 1 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 11 | - | external | 2 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 11 | - | unresolved | 1 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request_impl` | 14 | - | external | 13 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request_impl` | 14 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 10 |
> Omission summary shows 8 of 511 groups; 503 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 678; effect analysis evaluated: 460, partial: 37, unavailable: 181. Counts include steps omitted from the displayed trace.

Collector observations for 497 source steps with known totals: observed: 3351, emitted: 3061, omitted: 290. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `build_context` | `available` | `partial` | `available` | `24` | `20` | `4` |
| `_normalise_focus` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `isinstance (src/llm_wiki_cli/api.py:_normalise_focus)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `list (src/llm_wiki_cli/api.py:_normalise_focus)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_normalize_optional_knowledge_mode` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `', '.join (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `repr (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `InvalidRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `cast (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_validate_protocol_request` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `isinstance (src/llm_wiki_engine/conte…validate_protocol_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. build_context"]
    s2["2. _normalise_focus"]
    s3["3. isinstance (src/llm_wiki_cli/api.py:_normalise_focus)"]
    s4["4. list (src/llm_wiki_cli/api.py:_normalise_focus)"]
    s5["5. _normalize_optional_knowledge_mode"]
    s6["6. isinstance (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)"]
    s7["7. ', '.join (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)"]
    s8["8. repr (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)"]
    s9["9. InvalidRequestError"]
    s10["10. cast (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)"]
    s11["11. _validate_protocol_request"]
    s12["12. isinstance (src/llm_wiki_engine/conte…validate_protocol_request)"]
    s1 -->|"_normalise_focus(focus)"| s2
    s2 -. "isinstance (src/llm_wiki_cli/api.py:_normalise_focus)(focus, str)" .-> s3
    s2 -. "list (src/llm_wiki_cli/api.py:_normalise_focus)(focus)" .-> s4
    s1 -->|"_normalize_optional_knowledge_mode(knowledge_mode)"| s5
    s5 -. "isinstance (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)(value, str)" .-> s6
    s5 -. "', '.join (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)(...)" .-> s7
    s5 -. "repr (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)(item)" .-> s8
    s5 -->|"InvalidRequestError(..., code='invalid-request', details={...})"| s9
    s5 -. "cast (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)(KnowledgeMode, value)" .-> s10
    s1 -->|"_validate_protocol_request(request)"| s11
    s11 -. "isinstance (src/llm_wiki_engine/conte…validate_protocol_request)(data, dict)" .-> s12
    click s1 "../modules/api.md"
    click s2 "../modules/api.md"
    click s5 "../modules/api.md"
    click s9 "../modules/api.md"
    click s11 "../modules/context_request_format.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `build_context` | `src_dir: str`, `budget: int`, `format: str`, `focus: str \| list[str]`, `filters: dict[str, Any] \| None`, `wiki_dir: str`, `prefer_fresh: bool`, `allow_external_src: bool` | `context_cmd`, `CONTEXT_KNOWLEDGE_PROTOCOL_VERSION`, `KNOWLEDGE_MODE_REQUEST_FIELD`, `PathValidationError`, `context_cmd`, `context_cmd`, `MarkdownContextResult`, `ContextPayload` | `request[...]`, `result[...]` | `cast(...)`, `cast(...)` |
| `_normalise_focus` | `focus: str \| list[str]` | - | - | `[...]`, `[...]`, `[...]`, `list(...)` |
| `isinstance (src/llm_wiki_cli/api.py:_normalise_focus)` | - | - | - | - |
| `list (src/llm_wiki_cli/api.py:_normalise_focus)` | - | - | - | - |
| `_normalize_optional_knowledge_mode` | `value: object` | `KNOWLEDGE_MODE_VALUES`, `KNOWLEDGE_MODE_VALUES`, `KNOWLEDGE_MODE_REQUEST_FIELD`, `KnowledgeMode` | - | `None`, `cast(...)` |
| `isinstance (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | - | - | - | - |
| `', '.join (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | - | - | - | - |
| `repr (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | - | - | - | - |
| `InvalidRequestError` | - | - | - | - |
| `cast (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode)` | - | - | - | - |
| `_validate_protocol_request` | `data: object` | `PROTOCOL_VERSION`, `ProtocolRequestError`, `_PROTOCOL_REQUEST_KEYS` | `exc.protocol` | `_validate_protocol_request_impl(...)` |
| `isinstance (src/llm_wiki_engine/conte…validate_protocol_request)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| build_context | _normalise_focus | 1525 | `_normalise_focus(focus)` |
| _normalise_focus | isinstance (src/llm_wiki_cli/api.py:_normalise_focus) | 3773 | `isinstance(focus, str)` |
| _normalise_focus | list (src/llm_wiki_cli/api.py:_normalise_focus) | 3779 | `list(focus)` |
| build_context | _normalize_optional_knowledge_mode | 1526 | `_normalize_optional_knowledge_mode(knowledge_mode)` |
| _normalize_optional_knowledge_mode | isinstance (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode) | 417 | `isinstance(value, str)` |
| _normalize_optional_knowledge_mode | ', '.join (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode) | 418 | `', '.join(...)` |
| _normalize_optional_knowledge_mode | repr (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode) | 418 | `repr(item)` |
| _normalize_optional_knowledge_mode | InvalidRequestError | 419 | `InvalidRequestError(..., code='invalid-request', details={...})` |
| _normalize_optional_knowledge_mode | cast (src/llm_wiki_cli/api.py:_…e_optional_knowledge_mode) | 424 | `cast(KnowledgeMode, value)` |
| build_context | _validate_protocol_request | 1542 | `context_cmd._validate_protocol_request(request)` |
| _validate_protocol_request | isinstance (src/llm_wiki_engine/conte…validate_protocol_request) | 144 | `isinstance(data, dict)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_normalise_focus` | `isinstance` | 3773 |
| external_call | `_normalize_optional_knowledge_mode` | `isinstance` | 417 |
| unresolved_call | `_normalize_optional_knowledge_mode` | `', '.join` | 418 |
| external_call | `_normalize_optional_knowledge_mode` | `cast` | 424 |
| external_call | `_validate_protocol_request` | `isinstance` | 144 |
| step_limit | `build_context` | `first 12 steps` | 0 |
| truncated_flow | `build_context` | `depth limit` | 0 |

## Behavior

Normalizes focus values, validates the versioned context request, and builds a
token-bounded response from the selected source and wiki. JSON mode returns the
payload with any warnings; Markdown mode returns rendered content alongside the
same payload and warnings. Path, workspace, and request failures remain
separate public API categories, and read-only mode is the default.

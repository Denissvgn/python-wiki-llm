# build_qualified_context

**Entry point:** `build_qualified_context` (`api`)
**Source:** [context_packet_builder](../modules/context_packet_builder.md)
**Modules touched:** [analysis_capture](../modules/analysis_capture.md), [analysis_compatibility](../modules/analysis_compatibility.md), [canonical_json](../modules/canonical_json.md), and 71 more

**Complete modules touched:**

- [analysis_capture](../modules/analysis_capture.md)
- [analysis_compatibility](../modules/analysis_compatibility.md)
- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [common](../modules/common.md)
- [context_packet](../modules/context_packet.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [context_service](../modules/context_service.md)
- [data_flow](../modules/data_flow.md)
- [dependency_versions](../modules/dependency_versions.md)
- [dockerfile_parser](../modules/dockerfile_parser.md)
- [documentation_queries](../modules/documentation_queries.md)
- [domain_pack](../modules/domain_pack.md)
- [entrypoints](../modules/entrypoints.md)
- [extraction_service](../modules/extraction_service.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [gitignore](../modules/gitignore.md)
- [go_calls](../modules/go_calls.md)
- [host](../modules/host.md)
- [immutable](../modules/immutable.md)
- [implementation_evidence](../modules/implementation_evidence.md)
- [imports](../modules/imports.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_state](../modules/infrastructure_state.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [integrations](../modules/integrations.md)
- [io](../modules/io.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_consumption](../modules/knowledge_consumption.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_freshness](../modules/knowledge_freshness.md)
- [knowledge_generation](../modules/knowledge_generation.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_index](../modules/knowledge_index.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_model](../modules/knowledge_model.md)
- [knowledge_observability](../modules/knowledge_observability.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_packs](../modules/knowledge_packs.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_verification](../modules/knowledge_verification.md)
- [maintenance_evidence](../modules/maintenance_evidence.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_shapes](../modules/maintenance_shapes.md)
- [maintenance_state](../modules/maintenance_state.md)
- [maintenance_status](../modules/maintenance_status.md)
- [manifest_storage](../modules/manifest_storage.md)
- [normalization_diagnostics](../modules/normalization_diagnostics.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [packet_field_policy](../modules/packet_field_policy.md)
- [path_policy](../modules/path_policy.md)
- [paths](../modules/paths.md)
- [plugins](../modules/plugins.md)
- [python_bindings](../modules/python_bindings.md)
- [python_calls](../modules/python_calls.md)
- [python_implementation](../modules/python_implementation.md)
- [python_imports](../modules/python_imports.md)
- [query_request_format](../modules/query_request_format.md)
- [services_dependencies](../modules/services_dependencies.md)
- [source_metadata](../modules/source_metadata.md)
- [source_retirement](../modules/source_retirement.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)
- [verification_contracts](../modules/verification_contracts.md)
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
    participant p0 as build_qualified_context
    participant p1 as _normalized_request
    participant p2 as _packet_contract_for_request
    participant p3 as capture_context_read
    participant p4 as build_context_from_captured_read
    participant p5 as _protocol_success_payload
    participant p6 as _fit_knowledge_packet_response
    participant p7 as packet_from_captured_response
    participant p8 as _candidate_packet_size
    participant p9 as uses_builtin_context_source
    participant p10 as _render_markdown
    participant p11 as _build_legacy_context_from_captured_read
    participant p12 as _build_knowledge_context_from_captured_read
    participant p13 as _assert_selection_unchanged
    participant p14 as _validate_protocol_request
    participant p15 as validate_context_packet
    participant p16 as validate_source_root
    participant p17 as guard_maintenance_owner
    participant p18 as resolve_source_selection
    participant p19 as capture_source_selection_inputs
    participant p20 as validate_live_query_source_selection
    participant p21 as build_source_snapshot
    participant p22 as _guard_windows_inputs
    participant p23 as _assert_source_unchanged
    participant p24 as retained_empty_module_paths_from_wiki
    participant p25 as _assert_source_inputs_unchanged
    participant p26 as _wiki_anchor
    participant p27 as get_entry_points
    participant p28 as read_console_scripts
    participant p29 as bool (src/llm_wiki_cli/services…y:build_qualified_context)
    participant p30 as normalized.get (src/llm_wiki_cli/services…y:build_qualified_context)
    p0->>p1: _normalized_request
    p0->>p2: _packet_contract_for_request
    p0->>p3: capture_context_read
    p0->>p4: build_context_from_captured_read
    p0->>p5: _protocol_success_payload
    p0->>p6: _fit_knowledge_packet_response
    p0->>p7: packet_from_captured_response
    p6->>p8: _candidate_packet_size
    p7->>p9: uses_builtin_context_source
    p5->>p10: _render_markdown
    p4->>p11: _build_legacy_context_from_captured_read
    p4->>p12: _build_knowledge_context_from_captured_read
    p7->>p13: _assert_selection_unchanged
    p1->>p14: _validate_protocol_request
    p7->>p15: validate_context_packet
    p3->>p16: validate_source_root
    p3->>p17: guard_maintenance_owner
    p3->>p18: resolve_source_selection
    p3->>p19: capture_source_selection_inputs
    p3->>p20: validate_live_query_source_selection
    p3->>p21: build_source_snapshot
    p3->>p22: _guard_windows_inputs
    p3->>p23: _assert_source_unchanged
    p3->>p24: retained_empty_module_paths_from_wiki
    p3->>p25: _assert_source_inputs_unchanged
    p3->>p26: _wiki_anchor
    p3->>p27: get_entry_points
    p3->>p28: read_console_scripts
    p0-->>p29: bool (src/llm_wiki_cli/services…y:build_qualified_context)(...)
    p0-->>p30: normalized.get (src/llm_wiki_cli/services…y:build_qualified_context)('knowledge_mode')
```

> Call sequence diagram shows 30 of 5197 interactions; 5167 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1596 (1595 omitted); unresolved 1 of 1789 (1788 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/context_packet_builder.py:_normalized_request` | 2 | - | external | 3 |
| `src/llm_wiki_cli/services/context_packet_builder.py:_normalized_request` | 2 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 2 |
| `src/llm_wiki_cli/services/context_packet_builder.py:_normalized_request` | 2 | - | unresolved | 3 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 11 | - | external | 2 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 11 | - | unresolved | 1 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 11 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 1 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request_impl` | 14 | - | external | 13 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request_impl` | 14 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 13 |
> Omission summary shows 8 of 1292 groups; 1284 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1813; effect analysis evaluated: 1247, partial: 64, unavailable: 502. Counts include steps omitted from the displayed trace.

Collector observations for 1311 source steps with known totals: observed: 7501, emitted: 7127, omitted: 374. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `build_qualified_context` | `available` | `evaluated` | `available` | `14` | `14` | `0` |
| `_normalized_request` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProtocolRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `deepcopy (src/llm_wiki_cli/services…er.py:_normalized_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `dict (src/llm_wiki_cli/services…er.py:_normalized_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `candidate.get (src/llm_wiki_cli/services…er.py:_normalized_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProtocolRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `candidate.setdefault` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `candidate.setdefault` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_validate_protocol_request` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `isinstance (src/llm_wiki_engine/conte…validate_protocol_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. build_qualified_context"]
    s2["2. _normalized_request"]
    s3["3. isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)"]
    s4["4. ProtocolRequestError"]
    s5["5. deepcopy (src/llm_wiki_cli/services…er.py:_normalized_request)"]
    s6["6. dict (src/llm_wiki_cli/services…er.py:_normalized_request)"]
    s7["7. candidate.get (src/llm_wiki_cli/services…er.py:_normalized_request)"]
    s8["8. ProtocolRequestError"]
    s9["9. candidate.setdefault"]
    s10["10. candidate.setdefault"]
    s11["11. _validate_protocol_request"]
    s12["12. isinstance (src/llm_wiki_engine/conte…validate_protocol_request)"]
    s1 -->|"_normalized_request(...)"| s2
    s2 -. "isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)(request, Mapping)" .-> s3
    s2 -->|"ProtocolRequestError('Request must be a JSON object.', 'request')"| s4
    s2 -. "deepcopy (src/llm_wiki_cli/services…er.py:_normalized_request)(dict(...))" .-> s5
    s2 -. "dict (src/llm_wiki_cli/services…er.py:_normalized_request)(request)" .-> s6
    s2 -. "candidate.get (src/llm_wiki_cli/services…er.py:_normalized_request)('protocol')" .-> s7
    s2 -->|"ProtocolRequestError('Compact source metadata requires the budgeted context operation.', 'protocol', protocol=CONTEXT_COMPACT_PROTOCOL_VERSION)"| s8
    s2 -. "candidate.setdefault('knowledge_mode', 'auto')" .-> s9
    s2 -. "candidate.setdefault('filters', {...})" .-> s10
    s2 -->|"_validate_protocol_request(candidate)"| s11
    s11 -. "isinstance (src/llm_wiki_engine/conte…validate_protocol_request)(data, dict)" .-> s12
    click s1 "../modules/context_packet_builder.md"
    click s2 "../modules/context_packet_builder.md"
    click s4 "../modules/context_request_format.md"
    click s8 "../modules/context_request_format.md"
    click s11 "../modules/context_request_format.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `build_qualified_context` | `src_dir: str`, `wiki_dir: str`, `request: Mapping[str, Any] \| None`, `allow_external_src: bool`, `read_only: bool`, `job_request: ExtractionJobRequest \| None`, `plan_reporter: Callable[[ExtractionJobPlan], None] \| None`, `source_selection: str \| Path \| None` | `_KNOWLEDGE_PACKET_CONTRACT`, `_KNOWLEDGE_PACKET_CONTRACT`, `context_service`, `_KNOWLEDGE_PACKET_CONTRACT` | `response[...]` | `packet_from_captured_response(...)` |
| `_normalized_request` | `request: Mapping[str, Any]` | `Mapping`, `CONTEXT_COMPACT_PROTOCOL_VERSION`, `CONTEXT_COMPACT_PROTOCOL_VERSION`, `CONTEXT_KNOWLEDGE_PROTOCOL_VERSION` | `candidate[...]` | `context_service._validate_protocol_request(...)` |
| `isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)` | - | - | - | - |
| `ProtocolRequestError` | - | - | - | - |
| `deepcopy (src/llm_wiki_cli/services…er.py:_normalized_request)` | - | - | - | - |
| `dict (src/llm_wiki_cli/services…er.py:_normalized_request)` | - | - | - | - |
| `candidate.get (src/llm_wiki_cli/services…er.py:_normalized_request)` | - | - | - | - |
| `ProtocolRequestError` | - | - | - | - |
| `candidate.setdefault` | - | - | - | - |
| `candidate.setdefault` | - | - | - | - |
| `_validate_protocol_request` | `data: object` | `PROTOCOL_VERSION`, `ProtocolRequestError`, `_PROTOCOL_REQUEST_KEYS` | `exc.protocol` | `_validate_protocol_request_impl(...)` |
| `isinstance (src/llm_wiki_engine/conte…validate_protocol_request)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| build_qualified_context | _normalized_request | 1271 | `_normalized_request(...)` |
| _normalized_request | isinstance (src/llm_wiki_cli/services…er.py:_normalized_request) | 1772 | `isinstance(request, Mapping)` |
| _normalized_request | ProtocolRequestError | 1773 | `context_service.ProtocolRequestError('Request must be a JSON object.', 'request')` |
| _normalized_request | deepcopy (src/llm_wiki_cli/services…er.py:_normalized_request) | 1777 | `deepcopy(dict(...))` |
| _normalized_request | dict (src/llm_wiki_cli/services…er.py:_normalized_request) | 1777 | `dict(request)` |
| _normalized_request | candidate.get (src/llm_wiki_cli/services…er.py:_normalized_request) | 1778 | `candidate.get('protocol')` |
| _normalized_request | ProtocolRequestError | 1779 | `context_service.ProtocolRequestError('Compact source metadata requires the budgeted context operation.', 'protocol', protocol=CONTEXT_COMPACT_PROTOCOL_VERSION)` |
| _normalized_request | candidate.setdefault | 1785 | `candidate.setdefault('knowledge_mode', 'auto')` |
| _normalized_request | candidate.setdefault | 1786 | `candidate.setdefault('filters', {...})` |
| _normalized_request | _validate_protocol_request | 1787 | `context_service._validate_protocol_request(candidate)` |
| _validate_protocol_request | isinstance (src/llm_wiki_engine/conte…validate_protocol_request) | 144 | `isinstance(data, dict)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_normalized_request` | `isinstance` | 1772 |
| external_call | `_normalized_request` | `deepcopy` | 1777 |
| unresolved_call | `_normalized_request` | `candidate.get` | 1778 |
| unresolved_call | `_normalized_request` | `candidate.setdefault` | 1785 |
| unresolved_call | `_normalized_request` | `candidate.setdefault` | 1786 |
| external_call | `_validate_protocol_request` | `isinstance` | 144 |
| step_limit | `build_qualified_context` | `first 12 steps` | 0 |
| truncated_flow | `build_qualified_context` | `depth limit` | 0 |

## Behavior

This flow starts at `build_qualified_context` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

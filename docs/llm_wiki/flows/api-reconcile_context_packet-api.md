# reconcile_context_packet

**Entry point:** `reconcile_context_packet` (`api`)
**Source:** [api](../modules/api.md)
**Modules touched:** [analysis_compatibility](../modules/analysis_compatibility.md), [api](../modules/api.md), [canonical_json](../modules/canonical_json.md), [change_selection](../modules/change_selection.md), and 52 more

**Complete modules touched:**

- [analysis_compatibility](../modules/analysis_compatibility.md)
- [api](../modules/api.md)
- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [common](../modules/common.md)
- [context_packet](../modules/context_packet.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [context_service](../modules/context_service.md)
- [data_flow](../modules/data_flow.md)
- [dependency_versions](../modules/dependency_versions.md)
- [documentation_queries](../modules/documentation_queries.md)
- [domain_pack](../modules/domain_pack.md)
- [entrypoints](../modules/entrypoints.md)
- [extraction_service](../modules/extraction_service.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [gitignore](../modules/gitignore.md)
- [host](../modules/host.md)
- [imports](../modules/imports.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [integrations](../modules/integrations.md)
- [io](../modules/io.md)
- [knowledge_consumption](../modules/knowledge_consumption.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_freshness](../modules/knowledge_freshness.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_verification](../modules/knowledge_verification.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_state](../modules/maintenance_state.md)
- [maintenance_status](../modules/maintenance_status.md)
- [packet_field_policy](../modules/packet_field_policy.md)
- [path_policy](../modules/path_policy.md)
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
    participant p0 as reconcile_context_packet (src/llm_wiki_cli/api.py)
    participant p1 as reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py)
    participant p2 as _raise_context_packet_api_error
    participant p3 as validate_context_packet
    participant p4 as _raise_required_knowledge_api_error
    participant p5 as _require_unbudgeted_reconciliation
    participant p6 as build_qualified_context
    participant p7 as _reconcile_packet_views
    participant p8 as _validate_context_packet_bytes
    participant p9 as _normalized_request
    participant p10 as _packet_contract_for_request
    participant p11 as capture_context_read
    participant p12 as _reconciliation_facets
    participant p13 as build_context_from_captured_read
    participant p14 as _protocol_success_payload
    participant p15 as ContextPacketReconciliation._from_official_read
    participant p16 as _fit_knowledge_packet_response
    participant p17 as packet_from_captured_response
    participant p18 as _coerce_packet_bytes
    participant p19 as _candidate_packet_size
    participant p20 as uses_builtin_context_source
    participant p21 as _strict_json_payload
    participant p22 as _render_markdown
    participant p23 as _packet_contract_for_schema
    participant p24 as _validate_reconciliation_contract
    participant p25 as _build_legacy_context_from_captured_read
    participant p26 as _build_knowledge_context_from_captured_read
    participant p27 as _validate_packet_shape
    participant p28 as _assert_selection_unchanged
    participant p29 as describe_context_packet_error
    participant p30 as isinstance (src/llm_wiki_cli/services…ribe_context_packet_error)
    participant p31 as validation.packet.to_payload
    p0->>p1: reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py)
    p0->>p2: _raise_context_packet_api_error
    p1->>p3: validate_context_packet
    p2->>p4: _raise_required_knowledge_api_error
    p1->>p5: _require_unbudgeted_reconciliation
    p1->>p6: build_qualified_context
    p1->>p7: _reconcile_packet_views
    p3->>p8: _validate_context_packet_bytes
    p6->>p9: _normalized_request
    p6->>p10: _packet_contract_for_request
    p6->>p11: capture_context_read
    p7->>p12: _reconciliation_facets
    p6->>p13: build_context_from_captured_read
    p6->>p14: _protocol_success_payload
    p7->>p15: ContextPacketReconciliation._from_official_read
    p6->>p16: _fit_knowledge_packet_response
    p6->>p17: packet_from_captured_response
    p8->>p18: _coerce_packet_bytes
    p16->>p19: _candidate_packet_size
    p17->>p20: uses_builtin_context_source
    p8->>p21: _strict_json_payload
    p14->>p22: _render_markdown
    p8->>p23: _packet_contract_for_schema
    p15->>p24: _validate_reconciliation_contract
    p13->>p25: _build_legacy_context_from_captured_read
    p13->>p26: _build_knowledge_context_from_captured_read
    p8->>p27: _validate_packet_shape
    p17->>p28: _assert_selection_unchanged
    p29-->>p30: isinstance (src/llm_wiki_cli/services…ribe_context_packet_error)(error, HelperPreparationError)
    p1-->>p31: validation.packet.to_payload
```

> Call sequence diagram shows 30 of 2246 interactions; 2216 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 710 (709 omitted); unresolved 1 of 748 (747 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/context_packet.py:_coerce_packet_bytes` | 5 | - | external | 5 |
| `src/llm_wiki_engine/context_packet.py:_coerce_packet_bytes` | 5 | [src/llm_wiki_engine/context_packet.py](../modules/context_packet.md) | internal | 4 |
| `src/llm_wiki_engine/context_packet.py:_coerce_packet_bytes` | 5 | - | unresolved | 3 |
| `src/llm_wiki_engine/context_packet.py:_strict_json_payload` | 18 | - | unresolved | 1 |
| `src/llm_wiki_engine/context_packet.py:_strict_json_payload` | 18 | [src/llm_wiki_engine/context_packet.py](../modules/context_packet.md) | internal | 4 |
| `src/llm_wiki_engine/context_packet.py:_strict_json_payload` | 18 | - | external | 2 |
| `src/llm_wiki_engine/context_packet.py:_validate_json_tree` | 25 | - | external | 1 |
| `src/llm_wiki_engine/context_packet.py:_validate_json_tree` | 25 | - | unresolved | 1 |
> Omission summary shows 8 of 532 groups; 524 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 789; effect analysis evaluated: 561, partial: 39, unavailable: 189. Counts include steps omitted from the displayed trace.

Collector observations for 600 source steps with known totals: observed: 4013, emitted: 3693, omitted: 320. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `reconcile_context_packet (src/llm_wiki_cli/api.py)` | `available` | `evaluated` | `available` | `12` | `12` | `0` |
| `reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py)` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `validate_context_packet` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_validate_context_packet_bytes` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_coerce_packet_bytes` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `bytes (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TypeError (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ContextPacketMalformedError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `len (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ContextPacketMalformedError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. reconcile_context_packet (src/llm_wiki_cli/api.py)"]
    s2["2. reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py)"]
    s3["3. validate_context_packet"]
    s4["4. _validate_context_packet_bytes"]
    s5["5. _coerce_packet_bytes"]
    s6["6. isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)"]
    s7["7. isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)"]
    s8["8. bytes (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)"]
    s9["9. TypeError (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)"]
    s10["10. ContextPacketMalformedError"]
    s11["11. len (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)"]
    s12["12. ContextPacketMalformedError"]
    s1 -->|"reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py)(…)"| s2
    s2 -->|"validate_context_packet(packet_bytes)"| s3
    s3 -->|"_validate_context_packet_bytes(packet_bytes)"| s4
    s4 -->|"_coerce_packet_bytes(packet_bytes)"| s5
    s5 -. "isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)(value, bytes)" .-> s6
    s5 -. "isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)(value, (...))" .-> s7
    s5 -. "bytes (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)(value)" .-> s8
    s5 -. "TypeError (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)('packet_bytes must be bytes-like')" .-> s9
    s5 -->|"ContextPacketMalformedError('packet_bytes', 'must not be empty')"| s10
    s5 -. "len (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)(raw)" .-> s11
    s5 -->|"ContextPacketMalformedError('packet_bytes', ...)"| s12
    click s1 "../modules/api.md"
    click s2 "../modules/context_packet_builder.md"
    click s3 "../modules/context_packet.md"
    click s4 "../modules/context_packet.md"
    click s5 "../modules/context_packet.md"
    click s10 "../modules/context_packet.md"
    click s12 "../modules/context_packet.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `reconcile_context_packet (src/llm_wiki_cli/api.py)` | `packet_bytes: bytes \| bytearray \| memoryview`, `src_dir: str`, `wiki_dir: str`, `allow_external_src: bool`, `read_only: bool`, `source_selection: str \| Path \| None`, `comparison_policy: str \| None` | `PathValidationError`, `context_packet_service`, `context_cmd`, `context_cmd` | - | `reconciliation` |
| `reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py)` | `packet_bytes: bytes \| bytearray \| memoryview`, `src_dir: str`, `wiki_dir: str`, `allow_external_src: bool`, `read_only: bool`, `job_request: ExtractionJobRequest \| None`, `plan_reporter: Callable[[ExtractionJobPlan], None] \| None`, `source_selection: str \| Path \| None` | - | - | `_reconcile_packet_views(...)` |
| `validate_context_packet` | `packet_bytes: bytes \| bytearray \| memoryview`, `accepted_generators: Iterable[str] \| None` | - | - | `_validate_context_packet_bytes(...)`, `_validate_context_packet_bytes(...)` |
| `_validate_context_packet_bytes` | `packet_bytes: bytes \| bytearray \| memoryview` | - | - | `ContextPacketValidation(...)` |
| `_coerce_packet_bytes` | `value: bytes \| bytearray \| memoryview` | `_MAX_PACKET_BYTES`, `_MAX_PACKET_BYTES` | - | `raw` |
| `isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | - | - | - | - |
| `bytes (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | - | - | - | - |
| `TypeError (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | - | - | - | - |
| `ContextPacketMalformedError` | - | - | - | - |
| `len (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes)` | - | - | - | - |
| `ContextPacketMalformedError` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| reconcile_context_packet (src/llm_wiki_cli/api.py) | reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py) | 2105 | `context_packet_builder.reconcile_context_packet(packet_bytes, src_dir, wiki_dir, allow_external_src=allow_external_src, read_only=read_only, source_selection=source_selection)` |
| reconcile_context_packet (src/llm_wiki_cli/services/context_packet_builder.py) | validate_context_packet | 1603 | `validate_context_packet(packet_bytes)` |
| validate_context_packet | _validate_context_packet_bytes | 343 | `_validate_context_packet_bytes(packet_bytes)` |
| _validate_context_packet_bytes | _coerce_packet_bytes | 359 | `_coerce_packet_bytes(packet_bytes)` |
| _coerce_packet_bytes | isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes) | 648 | `isinstance(value, bytes)` |
| _coerce_packet_bytes | isinstance (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes) | 650 | `isinstance(value, (...))` |
| _coerce_packet_bytes | bytes (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes) | 651 | `bytes(value)` |
| _coerce_packet_bytes | TypeError (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes) | 653 | `TypeError('packet_bytes must be bytes-like')` |
| _coerce_packet_bytes | ContextPacketMalformedError | 655 | `ContextPacketMalformedError('packet_bytes', 'must not be empty')` |
| _coerce_packet_bytes | len (src/llm_wiki_engine/conte…t.py:_coerce_packet_bytes) | 656 | `len(raw)` |
| _coerce_packet_bytes | ContextPacketMalformedError | 657 | `ContextPacketMalformedError('packet_bytes', ...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_coerce_packet_bytes` | `isinstance` | 648 |
| external_call | `_coerce_packet_bytes` | `isinstance` | 650 |
| external_call | `_coerce_packet_bytes` | `bytes` | 651 |
| external_call | `_coerce_packet_bytes` | `TypeError` | 653 |
| step_limit | `reconcile_context_packet` | `first 12 steps` | 0 |
| truncated_flow | `reconcile_context_packet` | `depth limit` | 0 |

## Behavior

This flow starts at `reconcile_context_packet` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

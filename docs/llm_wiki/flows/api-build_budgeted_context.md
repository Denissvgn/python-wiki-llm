# build_budgeted_context

**Entry point:** `build_budgeted_context` (`api`)
**Source:** [api](../modules/api.md)
**Modules touched:** [analysis_compatibility](../modules/analysis_compatibility.md), [api](../modules/api.md), [bootstrap_runtime](../modules/bootstrap_runtime.md), [canonical_json](../modules/canonical_json.md), and 56 more

**Complete modules touched:**

- [analysis_compatibility](../modules/analysis_compatibility.md)
- [api](../modules/api.md)
- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [common](../modules/common.md)
- [context_budget](../modules/context_budget.md)
- [context_budget_format](../modules/context_budget_format.md)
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
- [knowledge_freshness](../modules/knowledge_freshness.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_observability](../modules/knowledge_observability.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_verification](../modules/knowledge_verification.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_state](../modules/maintenance_state.md)
- [maintenance_status](../modules/maintenance_status.md)
- [pack_interfaces](../modules/pack_interfaces.md)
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
- [token_counters](../modules/token_counters.md)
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
    participant p0 as build_budgeted_context (src/llm_wiki_cli/api.py)
    participant p1 as build_budgeted_context (src/llm_wiki_cli/services/context_budget.py)
    participant p2 as validate_budget_request
    participant p3 as capture_budget_read
    participant p4 as build_context_from_captured_read
    participant p5 as compact_packet_basis
    participant p6 as fit_payload
    participant p7 as validate_budgeted_context
    participant p8 as assert_budget_read_unchanged
    participant p9 as uses_builtin_context_source
    participant p10 as _packet_basis
    participant p11 as budget_request_identity
    participant p12 as capture_context_read
    participant p13 as _normalized_request
    participant p14 as changes_digest
    participant p15 as _assert_selection_unchanged
    participant p16 as select_changes
    participant p17 as _build_legacy_context_from_captured_read
    participant p18 as _build_knowledge_context_from_captured_read
    participant p19 as _normalize_budget_request
    participant p20 as affected_page_map
    participant p21 as compact_bytes
    participant p22 as refusal_diagnostics
    participant p23 as validate_budgeted_context_response
    participant p24 as _thaw_json
    participant p25 as _classified_sources
    participant p26 as hash_source_snapshot
    participant p27 as _hash
    participant p28 as _validate
    participant p29 as ValueError (src/llm_wiki_cli/services…py:build_budgeted_context)
    participant p30 as request.get (src/llm_wiki_cli/services…py:build_budgeted_context)
    p0->>p1: build_budgeted_context (src/llm_wiki_cli/services/context_budget.py)
    p1->>p2: validate_budget_request
    p1->>p3: capture_budget_read
    p1->>p4: build_context_from_captured_read
    p1->>p5: compact_packet_basis
    p1->>p6: fit_payload
    p1->>p7: validate_budgeted_context
    p1->>p8: assert_budget_read_unchanged
    p3->>p9: uses_builtin_context_source
    p5->>p10: _packet_basis
    p5->>p11: budget_request_identity
    p3->>p12: capture_context_read
    p4->>p13: _normalized_request
    p5->>p14: changes_digest
    p8->>p15: _assert_selection_unchanged
    p3->>p16: select_changes
    p4->>p17: _build_legacy_context_from_captured_read
    p4->>p18: _build_knowledge_context_from_captured_read
    p2->>p19: _normalize_budget_request
    p3->>p20: affected_page_map
    p3->>p21: compact_bytes
    p6->>p22: refusal_diagnostics
    p7->>p23: validate_budgeted_context_response
    p17->>p24: _thaw_json
    p18->>p25: _classified_sources
    p10->>p26: hash_source_snapshot
    p14->>p27: _hash
    p23->>p28: _validate
    p1-->>p29: ValueError (src/llm_wiki_cli/services…py:build_budgeted_context)('Exact mode requires an explicit trusted counter or --tokenizer FILE')
    p1-->>p30: request.get (src/llm_wiki_cli/services…py:build_budgeted_context)('counter_id')
```

> Call sequence diagram shows 30 of 2170 interactions; 2140 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 772 (771 omitted); unresolved 1 of 627 (626 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/context_request_format.py:validate_budget_request` | 3 | - | external | 4 |
| `src/llm_wiki_engine/context_request_format.py:validate_budget_request` | 3 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 2 |
| `src/llm_wiki_engine/context_request_format.py:validate_budget_request` | 3 | - | unresolved | 1 |
| `src/llm_wiki_engine/context_request_format.py:_normalize_budget_request` | 11 | - | unresolved | 9 |
| `src/llm_wiki_engine/context_request_format.py:_normalize_budget_request` | 11 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 9 |
| `src/llm_wiki_engine/context_request_format.py:_normalize_budget_request` | 11 | - | external | 6 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 25 | - | external | 2 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 25 | - | unresolved | 1 |
> Omission summary shows 8 of 574 groups; 566 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 772; effect analysis evaluated: 556, partial: 38, unavailable: 178. Counts include steps omitted from the displayed trace.

Collector observations for 594 source steps with known totals: observed: 3845, emitted: 3609, omitted: 236. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `build_budgeted_context (src/llm_wiki_cli/api.py)` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `build_budgeted_context (src/llm_wiki_cli/services/context_budget.py)` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `validate_budget_request` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (src/llm_wiki_engine/conte…y:validate_budget_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProtocolRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `data.get (src/llm_wiki_engine/conte…y:validate_budget_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProtocolRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_normalize_budget_request` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `allowed.add` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. build_budgeted_context (src/llm_wiki_cli/api.py)"]
    s2["2. build_budgeted_context (src/llm_wiki_cli/services/context_budget.py)"]
    s3["3. validate_budget_request"]
    s4["4. isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)"]
    s5["5. any (src/llm_wiki_engine/conte…y:validate_budget_request)"]
    s6["6. isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)"]
    s7["7. ProtocolRequestError"]
    s8["8. data.get (src/llm_wiki_engine/conte…y:validate_budget_request)"]
    s9["9. isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)"]
    s10["10. ProtocolRequestError"]
    s11["11. _normalize_budget_request"]
    s12["12. allowed.add"]
    s1 -->|"build_budgeted_context (src/llm_wiki_cli/services/context_budget.py)(…)"| s2
    s2 -->|"validate_budget_request(...)"| s3
    s3 -. "isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)(data, Mapping)" .-> s4
    s3 -. "any (src/llm_wiki_engine/conte…y:validate_budget_request)(...)" .-> s5
    s3 -. "isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)(key, str)" .-> s6
    s3 -->|"ProtocolRequestError('Request must be an object with string keys', 'request')"| s7
    s3 -. "data.get (src/llm_wiki_engine/conte…y:validate_budget_request)('protocol', CONTEXT_BUDGET_PROTOCOL_VERSION)" .-> s8
    s3 -. "isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)(protocol, str)" .-> s9
    s3 -->|"ProtocolRequestError('Unsupported context budget protocol', 'protocol')"| s10
    s3 -->|"_normalize_budget_request(data, protocol)"| s11
    s11 -. "allowed.add('source_metadata')" .-> s12
    b0["mutation legacy.update"]
    s2 -. "mutation legacy.update" .-> b0
    b1["mutation allowed.add"]
    s11 -. "mutation allowed.add" .-> b1
    click s1 "../modules/api.md"
    click s2 "../modules/context_budget.md"
    click s3 "../modules/context_request_format.md"
    click s7 "../modules/context_request_format.md"
    click s10 "../modules/context_request_format.md"
    click s11 "../modules/context_request_format.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `build_budgeted_context (src/llm_wiki_cli/api.py)` | `src_dir: str`, `wiki_dir: str`, `request: Mapping[str, Any] \| None`, `counter: TokenCounter \| None`, `allow_external_src: bool`, `source_selection: str \| Path \| None`, `comparison_policy: str \| None` | - | - | `build(...)` |
| `build_budgeted_context (src/llm_wiki_cli/services/context_budget.py)` | `src_dir`, `wiki_dir`, `request`, `counter: TokenCounter \| None`, `allow_external_src`, `source_selection` | `context`, `context`, `CONTEXT_COMPACT_PROTOCOL_VERSION` | - | `result` |
| `validate_budget_request` | `data: Mapping[str, Any]` | `Mapping`, `CONTEXT_BUDGET_PROTOCOL_VERSION`, `_BUDGET_REQUEST_DOMAINS`, `ProtocolRequestError` | `exc.protocol` | `_normalize_budget_request(...)` |
| `isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)` | - | - | - | - |
| `any (src/llm_wiki_engine/conte…y:validate_budget_request)` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)` | - | - | - | - |
| `ProtocolRequestError` | - | - | - | - |
| `data.get (src/llm_wiki_engine/conte…y:validate_budget_request)` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/conte…y:validate_budget_request)` | - | - | - | - |
| `ProtocolRequestError` | - | - | - | - |
| `_normalize_budget_request` | `data: Mapping[str, Any]`, `protocol: str` | `_V2_REQUEST_KEYS`, `CONTEXT_COMPACT_PROTOCOL_VERSION`, `_V2_REQUEST_KEYS`, `KNOWLEDGE_PROTOCOL_VERSION` | `legacy[...]`, `legacy[...]`, `legacy[...]` | `{...}` |
| `allowed.add` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| build_budgeted_context (src/llm_wiki_cli/api.py) | build_budgeted_context (src/llm_wiki_cli/services/context_budget.py) | 1620 | `build(src_dir, wiki_dir, request, counter=counter, allow_external_src=allow_external_src, source_selection=source_selection)` |
| build_budgeted_context (src/llm_wiki_cli/services/context_budget.py) | validate_budget_request | 461 | `validate_request(...)` |
| validate_budget_request | isinstance (src/llm_wiki_engine/conte…y:validate_budget_request) | 389 | `isinstance(data, Mapping)` |
| validate_budget_request | any (src/llm_wiki_engine/conte…y:validate_budget_request) | 389 | `any(...)` |
| validate_budget_request | isinstance (src/llm_wiki_engine/conte…y:validate_budget_request) | 389 | `isinstance(key, str)` |
| validate_budget_request | ProtocolRequestError | 390 | `ProtocolRequestError('Request must be an object with string keys', 'request')` |
| validate_budget_request | data.get (src/llm_wiki_engine/conte…y:validate_budget_request) | 391 | `data.get('protocol', CONTEXT_BUDGET_PROTOCOL_VERSION)` |
| validate_budget_request | isinstance (src/llm_wiki_engine/conte…y:validate_budget_request) | 392 | `isinstance(protocol, str)` |
| validate_budget_request | ProtocolRequestError | 393 | `ProtocolRequestError('Unsupported context budget protocol', 'protocol')` |
| validate_budget_request | _normalize_budget_request | 395 | `_normalize_budget_request(data, protocol)` |
| _normalize_budget_request | allowed.add | 405 | `allowed.add('source_metadata')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `legacy.update` | `build_budgeted_context` | 479 |
| mutation | `allowed.add` | `_normalize_budget_request` | 405 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `validate_budget_request` | `isinstance` | 389 |
| external_call | `validate_budget_request` | `any` | 389 |
| unresolved_call | `validate_budget_request` | `data.get` | 391 |
| external_call | `validate_budget_request` | `isinstance` | 392 |
| step_limit | `build_budgeted_context` | `first 12 steps` | 0 |
| truncated_flow | `build_budgeted_context` | `depth limit` | 0 |

## Behavior

This flow starts at `build_budgeted_context` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

Declared ordinary maintenance authority is required to remain coherent. A damaged owner or immutable marker produces a bounded `maintenance-authority-unavailable` refusal, with a safe original cause and an explicit matching committed-recovery template. No native packet or promoted fallback is returned, and no backup, identity, setup or repair is chosen by the read. The caller must preserve recovery preconditions and the original source/wiki boundaries.

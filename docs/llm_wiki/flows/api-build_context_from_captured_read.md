# build_context_from_captured_read

**Entry point:** `build_context_from_captured_read` (`api`)
**Source:** [context_packet_builder](../modules/context_packet_builder.md)
**Modules touched:** [context_packet](../modules/context_packet.md), [context_packet_builder](../modules/context_packet_builder.md), [context_request_format](../modules/context_request_format.md), and 9 more

**Complete modules touched:**

- [context_packet](../modules/context_packet.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [context_service](../modules/context_service.md)
- [documentation_queries](../modules/documentation_queries.md)
- [domain_pack](../modules/domain_pack.md)
- [implementation_evidence](../modules/implementation_evidence.md)
- [implementation_summary](../modules/implementation_summary.md)
- [knowledge_observability](../modules/knowledge_observability.md)
- [knowledge_verification](../modules/knowledge_verification.md)
- [maintenance_status](../modules/maintenance_status.md)
- [pack_interfaces](../modules/pack_interfaces.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as build_context_from_captured_read
    participant p1 as _normalized_request
    participant p2 as _build_legacy_context_from_captured_read
    participant p3 as _build_knowledge_context_from_captured_read
    participant p4 as _thaw_json
    participant p5 as _classified_sources
    participant p6 as _apply_protocol_filters
    participant p7 as _build_protocol_enrichment_from_captured_read
    participant p8 as _captured_query_service
    participant p9 as _explicit_filter_enrichment_from_captured_read
    participant p10 as _build_import_graph
    participant p11 as _validate_protocol_request
    participant p12 as _captured_source_payload
    participant p13 as _build_context_payload_with_freshness_preference
    participant p14 as _build_explicit_knowledge_response
    participant p15 as context_related_sources
    participant p16 as _build_context_payload
    participant p17 as _empty_knowledge_bounds
    participant p18 as _validate_protocol_request_impl
    participant p19 as _captured_source_classification
    participant p20 as _context_query_surface
    participant p21 as verification_summaries_for_concepts
    participant p22 as _context_freshness_rank_by_source
    participant p23 as _compact_typed_graph_status
    participant p24 as _symbol_pages_payload
    participant p25 as _fit_explicit_knowledge_response
    participant p26 as _surface_filter_payload
    participant p27 as _append_knowledge_context_warning
    participant p28 as current_pack
    participant p29 as isinstance (src/llm_wiki_cli/services…ext_from_captured_read, 2)
    participant p30 as warnings.append (src/llm_wiki_cli/services…ontext_from_captured_read)
    p0->>p1: _normalized_request
    p0->>p2: _build_legacy_context_from_captured_read
    p0->>p3: _build_knowledge_context_from_captured_read
    p2->>p4: _thaw_json
    p3->>p5: _classified_sources
    p2->>p6: _apply_protocol_filters
    p2->>p7: _build_protocol_enrichment_from_captured_read
    p3->>p8: _captured_query_service
    p3->>p9: _explicit_filter_enrichment_from_captured_read
    p2->>p10: _build_import_graph
    p1->>p11: _validate_protocol_request
    p3->>p12: _captured_source_payload
    p2->>p13: _build_context_payload_with_freshness_preference
    p3->>p14: _build_explicit_knowledge_response
    p10->>p15: context_related_sources
    p13->>p16: _build_context_payload
    p14->>p17: _empty_knowledge_bounds
    p11->>p18: _validate_protocol_request_impl
    p5->>p19: _captured_source_classification
    p7->>p20: _context_query_surface
    p7->>p21: verification_summaries_for_concepts
    p7->>p22: _context_freshness_rank_by_source
    p7->>p23: _compact_typed_graph_status
    p7->>p24: _symbol_pages_payload
    p14->>p25: _fit_explicit_knowledge_response
    p7->>p26: _surface_filter_payload
    p7->>p27: _append_knowledge_context_warning
    p15->>p28: current_pack
    p0-->>p29: isinstance (src/llm_wiki_cli/services…ext_from_captured_read, 2)(captured, CapturedContextRead)
    p2-->>p30: warnings.append (src/llm_wiki_cli/services…ontext_from_captured_read)('Could not get changed files from git. Treating all files as high priority.')
```

> Call sequence diagram shows 30 of 664 interactions; 634 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 275 (274 omitted); unresolved 1 of 217 (216 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/context_packet_builder.py:build_context_from_captured_read` | 1 | - | external | 1 |
| `src/llm_wiki_cli/services/context_packet_builder.py:_normalized_request` | 4 | - | external | 3 |
| `src/llm_wiki_cli/services/context_packet_builder.py:_normalized_request` | 4 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 2 |
| `src/llm_wiki_cli/services/context_packet_builder.py:_normalized_request` | 4 | - | unresolved | 3 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 13 | - | external | 2 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request` | 13 | - | unresolved | 1 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request_impl` | 16 | - | external | 13 |
| `src/llm_wiki_engine/context_request_format.py:_validate_protocol_request_impl` | 16 | [src/llm_wiki_engine/context_request_format.py](../modules/context_request_format.md) | internal | 13 |
> Omission summary shows 8 of 168 groups; 160 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 173; effect analysis evaluated: 129, partial: 4, unavailable: 40. Counts include steps omitted from the displayed trace.

Collector observations for 133 source steps with known totals: observed: 899, emitted: 850, omitted: 49. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `build_context_from_captured_read` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (src/llm_wiki_cli/services…ext_from_captured_read, 2)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TypeError (src/llm_wiki_cli/services…ontext_from_captured_read)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_normalized_request` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProtocolRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `deepcopy` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `dict (src/llm_wiki_cli/services…er.py:_normalized_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `candidate.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProtocolRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `candidate.setdefault` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `candidate.setdefault` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. build_context_from_captured_read"]
    s2["2. isinstance (src/llm_wiki_cli/services…ext_from_captured_read, 2)"]
    s3["3. TypeError (src/llm_wiki_cli/services…ontext_from_captured_read)"]
    s4["4. _normalized_request"]
    s5["5. isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)"]
    s6["6. ProtocolRequestError"]
    s7["7. deepcopy"]
    s8["8. dict (src/llm_wiki_cli/services…er.py:_normalized_request)"]
    s9["9. candidate.get"]
    s10["10. ProtocolRequestError"]
    s11["11. candidate.setdefault"]
    s12["12. candidate.setdefault"]
    s1 -. "isinstance (src/llm_wiki_cli/services…ext_from_captured_read, 2)(captured, CapturedContextRead)" .-> s2
    s1 -. "TypeError (src/llm_wiki_cli/services…ontext_from_captured_read)('captured must be a CapturedContextRead')" .-> s3
    s1 -->|"_normalized_request(request)"| s4
    s4 -. "isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)(request, Mapping)" .-> s5
    s4 -->|"ProtocolRequestError('Request must be a JSON object.', 'request')"| s6
    s4 -. "deepcopy(dict(...))" .-> s7
    s4 -. "dict (src/llm_wiki_cli/services…er.py:_normalized_request)(request)" .-> s8
    s4 -. "candidate.get('protocol')" .-> s9
    s4 -->|"ProtocolRequestError('Compact source metadata requires the budgeted context operation.', 'protocol', protocol=CONTEXT_COMPACT_PROTOCOL_VERSION)"| s10
    s4 -. "candidate.setdefault('knowledge_mode', 'auto')" .-> s11
    s4 -. "candidate.setdefault('filters', {...})" .-> s12
    click s1 "../modules/context_packet_builder.md"
    click s4 "../modules/context_packet_builder.md"
    click s6 "../modules/context_request_format.md"
    click s10 "../modules/context_request_format.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `build_context_from_captured_read` | `captured: CapturedContextRead`, `request: Mapping[str, Any]`, `freshness_ranking_out: dict[str, int] \| None` | `CapturedContextRead`, `context_service` | - | `_build_legacy_context_from_captured_read(...)`, `_build_knowledge_context_from_captured_read(...)` |
| `isinstance (src/llm_wiki_cli/services…ext_from_captured_read, 2)` | - | - | - | - |
| `TypeError (src/llm_wiki_cli/services…ontext_from_captured_read)` | - | - | - | - |
| `_normalized_request` | `request: Mapping[str, Any]` | `Mapping`, `CONTEXT_COMPACT_PROTOCOL_VERSION`, `CONTEXT_COMPACT_PROTOCOL_VERSION`, `CONTEXT_KNOWLEDGE_PROTOCOL_VERSION` | `candidate[...]` | `context_service._validate_protocol_request(...)` |
| `isinstance (src/llm_wiki_cli/services…er.py:_normalized_request)` | - | - | - | - |
| `ProtocolRequestError` | - | - | - | - |
| `deepcopy` | - | - | - | - |
| `dict (src/llm_wiki_cli/services…er.py:_normalized_request)` | - | - | - | - |
| `candidate.get` | - | - | - | - |
| `ProtocolRequestError` | - | - | - | - |
| `candidate.setdefault` | - | - | - | - |
| `candidate.setdefault` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| build_context_from_captured_read | isinstance (src/llm_wiki_cli/services…ext_from_captured_read, 2) | 876 | `isinstance(captured, CapturedContextRead)` |
| build_context_from_captured_read | TypeError (src/llm_wiki_cli/services…ontext_from_captured_read) | 877 | `TypeError('captured must be a CapturedContextRead')` |
| build_context_from_captured_read | _normalized_request | 878 | `_normalized_request(request)` |
| _normalized_request | isinstance (src/llm_wiki_cli/services…er.py:_normalized_request) | 1772 | `isinstance(request, Mapping)` |
| _normalized_request | ProtocolRequestError | 1773 | `context_service.ProtocolRequestError('Request must be a JSON object.', 'request')` |
| _normalized_request | deepcopy | 1777 | `deepcopy(dict(...))` |
| _normalized_request | dict (src/llm_wiki_cli/services…er.py:_normalized_request) | 1777 | `dict(request)` |
| _normalized_request | candidate.get | 1778 | `candidate.get('protocol')` |
| _normalized_request | ProtocolRequestError | 1779 | `context_service.ProtocolRequestError('Compact source metadata requires the budgeted context operation.', 'protocol', protocol=CONTEXT_COMPACT_PROTOCOL_VERSION)` |
| _normalized_request | candidate.setdefault | 1785 | `candidate.setdefault('knowledge_mode', 'auto')` |
| _normalized_request | candidate.setdefault | 1786 | `candidate.setdefault('filters', {...})` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `build_context_from_captured_read` | `isinstance` | 876 |
| external_call | `build_context_from_captured_read` | `TypeError` | 877 |
| external_call | `_normalized_request` | `isinstance` | 1772 |
| external_call | `_normalized_request` | `deepcopy` | 1777 |
| unresolved_call | `_normalized_request` | `candidate.get` | 1778 |
| unresolved_call | `_normalized_request` | `candidate.setdefault` | 1785 |
| unresolved_call | `_normalized_request` | `candidate.setdefault` | 1786 |
| step_limit | `build_context_from_captured_read` | `first 12 steps` | 0 |
| truncated_flow | `build_context_from_captured_read` | `depth limit` | 0 |

## Behavior

This flow starts at `build_context_from_captured_read` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# combine_ledgers

**Entry point:** `combine_ledgers` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [concept_identity](../modules/concept_identity.md), [host](../modules/host.md), [knowledge_governance](../modules/knowledge_governance.md), and 5 more

**Complete modules touched:**

- [canonical_json](../modules/canonical_json.md)
- [concept_identity](../modules/concept_identity.md)
- [host](../modules/host.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_model](../modules/knowledge_model.md)
- [validation](../modules/validation.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_merge](../modules/wiki_merge.md)
- [wiki_surface](../modules/wiki_surface.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as combine_ledgers
    participant p1 as GovernanceLedger.from_payload
    participant p2 as parse_governance_ledger
    participant p3 as _object
    participant p4 as _exact_fields
    participant p5 as _bundle_id
    participant p6 as _concept_uid
    participant p7 as _concept_kind
    participant p8 as _identity_value
    participant p9 as _parse_lifecycle_event
    participant p10 as _parse_review_event
    participant p11 as validate_governance_ledger
    participant p12 as require_mapping
    participant p13 as require_exact_fields
    participant p14 as validate_bundle_id
    participant p15 as validate_concept_uid
    participant p16 as validate_concept_kind
    participant p17 as _alias_type
    participant p18 as _event_id
    participant p19 as validate_alias_value
    participant p20 as _section_locator
    participant p21 as _hash
    participant p22 as _parse_review_evidence
    participant p23 as _parse_actor
    participant p24 as authored_event_time
    participant p25 as _machine_code
    participant p26 as _identity_ownership_key
    participant p27 as _validate_lifecycle_event_fields
    participant p28 as _validate_lifecycle_histories
    participant p29 as json.loads
    participant p30 as GovernanceLedger.from_payload(…).to_payload
    p0->>p1: GovernanceLedger.from_payload
    p1->>p2: parse_governance_ledger
    p2->>p3: _object
    p2->>p4: _exact_fields
    p2->>p5: _bundle_id
    p2->>p6: _concept_uid
    p2->>p7: _concept_kind
    p2->>p8: _identity_value
    p2->>p9: _parse_lifecycle_event
    p2->>p10: _parse_review_event
    p2->>p11: validate_governance_ledger
    p3->>p12: require_mapping
    p4->>p13: require_exact_fields
    p5->>p14: validate_bundle_id
    p6->>p15: validate_concept_uid
    p7->>p16: validate_concept_kind
    p8->>p17: _alias_type
    p9->>p18: _event_id
    p8->>p19: validate_alias_value
    p10->>p20: _section_locator
    p10->>p21: _hash
    p10->>p22: _parse_review_evidence
    p9->>p23: _parse_actor
    p9->>p24: authored_event_time
    p9->>p25: _machine_code
    p11->>p26: _identity_ownership_key
    p11->>p27: _validate_lifecycle_event_fields
    p11->>p28: _validate_lifecycle_histories
    p0-->>p29: json.loads(data)
    p0-->>p30: GovernanceLedger.from_payload(…).to_payload
```

> Call sequence diagram shows 30 of 434 interactions; 404 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 80 (79 omitted); unresolved 1 of 102 (101 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/validation.py:require_mapping` | 6 | - | external | 2 |
| `src/llm_wiki_engine/validation.py:require_mapping` | 6 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 3 |
| `src/llm_wiki_engine/validation.py:_validation_error` | 8 | - | external | 1 |
| `src/llm_wiki_engine/validation.py:_validation_error` | 8 | - | unresolved | 1 |
| `src/llm_wiki_engine/validation.py:require_mapping` | 6 | - | unresolved | 1 |
| `src/llm_wiki_engine/knowledge_governance.py:_object` | 5 | [src/llm_wiki_engine/knowledge_governance.py](../modules/knowledge_governance.md) | internal | 2 |
| `src/llm_wiki_engine/knowledge_governance.py:_object` | 5 | - | external | 1 |
| `src/llm_wiki_engine/validation.py:require_exact_fields` | 19 | - | external | 9 |
> Omission summary shows 8 of 106 groups; 98 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 253; effect analysis evaluated: 144, partial: 2, unavailable: 107. Counts include steps omitted from the displayed trace.

Collector observations for 146 source steps with known totals: observed: 652, emitted: 644, omitted: 8. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `combine_ledgers` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `GovernanceLedger.from_payload(…).to_payload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `GovernanceLedger.from_payload` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `parse_governance_ledger` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `_object` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `require_mapping` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `isinstance (src/llm_wiki_engine/validation.py:require_mapping)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_validation_error` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (src/llm_wiki_engine/validation.py:_validation_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_engine/validation.py:require_mapping)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_validation_error` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. combine_ledgers"]
    s2["2. GovernanceLedger.from_payload(…).to_payload"]
    s3["3. GovernanceLedger.from_payload"]
    s4["4. parse_governance_ledger"]
    s5["5. _object"]
    s6["6. require_mapping"]
    s7["7. isinstance (src/llm_wiki_engine/validation.py:require_mapping)"]
    s8["8. _validation_error"]
    s9["9. isinstance (src/llm_wiki_engine/validation.py:_validation_error)"]
    s10["10. error"]
    s11["11. isinstance (src/llm_wiki_engine/validation.py:require_mapping)"]
    s12["12. _validation_error"]
    s1 -. "GovernanceLedger.from_payload(…).to_payload(data not statically known)" .-> s2
    s1 -->|"GovernanceLedger.from_payload(json.loads(...))"| s3
    s3 -->|"parse_governance_ledger(payload, expected_bundle_id=expected_bundle_id)"| s4
    s4 -->|"_object(payload, 'governance')"| s5
    s5 -->|"require_mapping(value, error=GovernanceError(...), require_string_keys=True, key_error=GovernanceError(...))"| s6
    s6 -. "isinstance (src/llm_wiki_engine/validation.py:require_mapping)(value, Mapping)" .-> s7
    s6 -->|"_validation_error(error, error_context)"| s8
    s8 -. "isinstance (src/llm_wiki_engine/validation.py:_validation_error)(error, Exception)" .-> s9
    s8 -. "error(context)" .-> s10
    s6 -. "isinstance (src/llm_wiki_engine/validation.py:require_mapping)(key, str)" .-> s11
    s6 -->|"_validation_error(..., error_context)"| s12
    click s1 "../modules/wiki_merge.md"
    click s3 "../modules/knowledge_governance.md"
    click s4 "../modules/knowledge_governance.md"
    click s5 "../modules/knowledge_governance.md"
    click s6 "../modules/validation.md"
    click s8 "../modules/validation.md"
    click s12 "../modules/validation.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `combine_ledgers` | `ours: bytes`, `theirs: bytes`, `base: bytes \| None` | `GovernanceError`, `GovernanceError` | `merged[...]`, `result[...]`, `result[...]` | `None`, `None`, `...`, `None`, `None`, `...`, `None` |
| `GovernanceLedger.from_payload(…).to_payload` | - | - | - | - |
| `GovernanceLedger.from_payload` | `payload: object`, `expected_bundle_id: str \| None` | - | - | `parse_governance_ledger(...)` |
| `parse_governance_ledger` | `payload: object`, `expected_bundle_id: str \| None` | `GOVERNANCE_SCHEMA_VERSION`, `GOVERNANCE_SCHEMA_VERSION`, `ALIAS_NATURAL_KEY`, `ALIAS_LOCATOR` | `concepts[...]`, `aliases[...]` | `validate_governance_ledger(...)` |
| `_object` | `value: object`, `path: str` | - | - | `dict(...)` |
| `require_mapping` | `value: object`, `error: _ValidationError`, `error_context: str`, `require_string_keys: bool`, `key_error: _ValidationError \| None`, `require_utf8_keys: bool`, `utf8_key_error: _ValidationError \| None` | `Mapping` | - | `value` |
| `isinstance (src/llm_wiki_engine/validation.py:require_mapping)` | - | - | - | - |
| `_validation_error` | `error: _ValidationError`, `context: str` | - | - | `...` |
| `isinstance (src/llm_wiki_engine/validation.py:_validation_error)` | - | - | - | - |
| `error` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/validation.py:require_mapping)` | - | - | - | - |
| `_validation_error` | `error: _ValidationError`, `context: str` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| combine_ledgers | GovernanceLedger.from_payload(…).to_payload | 539 | `GovernanceLedger.from_payload(json.loads(data)).to_payload(data not statically known)` |
| combine_ledgers | GovernanceLedger.from_payload | 539 | `GovernanceLedger.from_payload(json.loads(...))` |
| GovernanceLedger.from_payload | parse_governance_ledger | 299 | `parse_governance_ledger(payload, expected_bundle_id=expected_bundle_id)` |
| parse_governance_ledger | _object | 433 | `_object(payload, 'governance')` |
| _object | require_mapping | 3486 | `require_mapping(value, error=GovernanceError(...), require_string_keys=True, key_error=GovernanceError(...))` |
| require_mapping | isinstance (src/llm_wiki_engine/validation.py:require_mapping) | 783 | `isinstance(value, Mapping)` |
| require_mapping | _validation_error | 784 | `_validation_error(error, error_context)` |
| _validation_error | isinstance (src/llm_wiki_engine/validation.py:_validation_error) | 95 | `isinstance(error, Exception)` |
| _validation_error | error | 95 | `error(context)` |
| require_mapping | isinstance (src/llm_wiki_engine/validation.py:require_mapping) | 787 | `isinstance(key, str)` |
| require_mapping | _validation_error | 788 | `_validation_error(..., error_context)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `combine_ledgers` | `GovernanceLedger.from_payload(json.loads(data)).to_payload` | 539 |
| external_call | `require_mapping` | `isinstance` | 783 |
| external_call | `_validation_error` | `isinstance` | 95 |
| unresolved_call | `_validation_error` | `error` | 95 |
| external_call | `require_mapping` | `isinstance` | 787 |
| step_limit | `combine_ledgers` | `first 12 steps` | 0 |
| truncated_flow | `combine_ledgers` | `depth limit` | 0 |

## Behavior

This flow starts at `combine_ledgers` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# recorded_texts

**Entry point:** `recorded_texts` (`api`)
**Source:** [described_pages](../modules/described_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [source_retirement](../modules/source_retirement.md), [sync_manifest](../modules/sync_manifest.md), [validation](../modules/validation.md), and 1 more

**Complete modules touched:**

- [described_pages](../modules/described_pages.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as recorded_texts
    participant p1 as historical_entity_semantics
    participant p2 as retired_entity_semantics
    participant p3 as read_entity_retirement_state
    participant p4 as canonical_path
    participant p5 as ManifestPageSource.from_payload
    participant p6 as _entry_for
    participant p7 as _mapping_value
    participant p8 as _validate_page_id
    participant p9 as _validate_exact_keys
    participant p10 as SourceRetirementError
    participant p11 as portable_path_key
    participant p12 as ManifestPageSource
    participant p13 as WikiSurfaceError
    participant p14 as SyncManifestError
    participant p15 as require_mapping
    participant p16 as PageKind
    participant p17 as require_exact_fields
    participant p18 as is_safe_page_id
    participant p19 as dict
    participant p20 as (…).get (src/llm_wiki_cli/services…ed_pages.py:recorded_texts)
    participant p21 as manifest.sources.get(…).get
    participant p22 as manifest.sources.get (src/llm_wiki_cli/services…ed_pages.py:recorded_texts)
    participant p23 as (…).get (src/llm_wiki_engine/sourc…istorical_entity_semantics)
    participant p24 as manifest.sources.get (src/llm_wiki_engine/sourc…istorical_entity_semantics)
    participant p25 as source.get
    participant p26 as isinstance (src/llm_wiki_engine/sourc…istorical_entity_semantics)
    participant p27 as generated.get
    participant p28 as duplicates.get
    p0->>p1: historical_entity_semantics
    p1->>p2: retired_entity_semantics
    p2->>p3: read_entity_retirement_state
    p3->>p4: canonical_path
    p3->>p5: ManifestPageSource.from_payload
    p4->>p6: _entry_for
    p5->>p7: _mapping_value
    p4->>p8: _validate_page_id
    p5->>p9: _validate_exact_keys
    p3->>p10: SourceRetirementError
    p3->>p11: portable_path_key
    p5->>p12: ManifestPageSource
    p4->>p13: WikiSurfaceError
    p5->>p14: SyncManifestError
    p7->>p15: require_mapping
    p6->>p16: PageKind
    p9->>p17: require_exact_fields
    p8->>p18: is_safe_page_id
    p1-->>p19: dict(baseline)
    p0-->>p20: (…).get (src/llm_wiki_cli/services…ed_pages.py:recorded_texts)('module')
    p0-->>p21: manifest.sources.get(…).get('generated_semantics')
    p0-->>p22: manifest.sources.get (src/llm_wiki_cli/services…ed_pages.py:recorded_texts)(owner.source_path, {...})
    p1-->>p23: (…).get (src/llm_wiki_engine/sourc…istorical_entity_semantics)(owner)
    p1-->>p24: manifest.sources.get (src/llm_wiki_engine/sourc…istorical_entity_semantics)(owner.source_path, {...})
    p1-->>p25: source.get('generated_semantics', {...})
    p1-->>p26: isinstance (src/llm_wiki_engine/sourc…istorical_entity_semantics)(generated, Mapping)
    p1-->>p27: generated.get('entity_occurrences', {...})
    p1-->>p26: isinstance (src/llm_wiki_engine/sourc…istorical_entity_semantics)(duplicates, Mapping)
    p1-->>p28: duplicates.get(owner.entity_name)
    p1-->>p26: isinstance (src/llm_wiki_engine/sourc…istorical_entity_semantics)(occurrences, list)
```

> Call sequence diagram shows 30 of 94 interactions; 64 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 34 (30 omitted); unresolved 8 of 25 (17 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/source_retirement.py:read_entity_retirement_state` | 5 | - | external | 21 |
| `src/llm_wiki_engine/source_retirement.py:read_entity_retirement_state` | 5 | [src/llm_wiki_engine/source_retirement.py](../modules/source_retirement.md) | internal | 8 |
| `src/llm_wiki_engine/source_retirement.py:read_entity_retirement_state` | 5 | - | unresolved | 6 |
| `src/llm_wiki_engine/wiki_surface.py:_entry_for` | 16 | - | external | 1 |
| `src/llm_wiki_engine/wiki_surface.py:_entry_for` | 16 | [src/llm_wiki_engine/wiki_surface.py](../modules/wiki_surface.md) | internal | 1 |
| `src/llm_wiki_engine/wiki_surface.py:_validate_page_id` | 20 | [src/llm_wiki_engine/wiki_surface.py](../modules/wiki_surface.md) | internal | 3 |
| `src/llm_wiki_engine/wiki_surface.py:canonical_path` | 15 | - | unresolved | 1 |
| `src/llm_wiki_engine/validation.py:portable_path_key` | 29 | - | unresolved | 1 |
> Omission summary shows 8 of 17 groups; 9 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 36; effect analysis evaluated: 12, partial: 2, unavailable: 22. Counts include steps omitted from the displayed trace.

Collector observations for 14 source steps with known totals: observed: 83, emitted: 78, omitted: 5. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `recorded_texts` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `historical_entity_semantics` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `(…).get (src/llm_wiki_engine/sourc…istorical_entity_semantics)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `retired_entity_semantics` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `read_entity_retirement_state` | `available` | `partial` | `available` | `16` | `13` | `3` |
| `isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SourceRetirementError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SourceRetirementError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. recorded_texts"]
    s2["2. historical_entity_semantics"]
    s3["3. (…).get (src/llm_wiki_engine/sourc…istorical_entity_semantics)"]
    s4["4. retired_entity_semantics"]
    s5["5. read_entity_retirement_state"]
    s6["6. isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)"]
    s7["7. set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)"]
    s8["8. set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)"]
    s9["9. SourceRetirementError"]
    s10["10. isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)"]
    s11["11. SourceRetirementError"]
    s12["12. set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)"]
    s1 -->|"historical_entity_semantics(manifest, owner, retired=retired)"| s2
    s2 -. "(…).get (src/llm_wiki_engine/sourc…istorical_entity_semantics)(owner)" .-> s3
    s2 -->|"retired_entity_semantics(manifest)"| s4
    s4 -->|"read_entity_retirement_state(manifest.generation_inputs)"| s5
    s5 -. "isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)(value, Mapping)" .-> s6
    s5 -. "set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)(value)" .-> s7
    s5 -. "set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)(value)" .-> s8
    s5 -->|"SourceRetirementError('Invalid entity retirement record shape')"| s9
    s5 -. "isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)(value[...], Mapping)" .-> s10
    s5 -->|"SourceRetirementError('Unsupported entity retirement schema or pages')"| s11
    s5 -. "set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)(data not statically known)" .-> s12
    b0["mutation keys.add"]
    s5 -. "mutation keys.add" .-> b0
    click s1 "../modules/described_pages.md"
    click s2 "../modules/source_retirement.md"
    click s4 "../modules/source_retirement.md"
    click s5 "../modules/source_retirement.md"
    click s9 "../modules/source_retirement.md"
    click s11 "../modules/source_retirement.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `recorded_texts` | `manifest: SyncManifest`, `owner: ManifestPageSource`, `retired: Mapping[ManifestPageSource, Mapping] \| None` | - | - | `historical_entity_semantics(...)`, `...` |
| `historical_entity_semantics` | `manifest: SyncManifest`, `owner: ManifestPageSource`, `retired: Mapping[ManifestPageSource, Mapping] \| None` | `Mapping`, `Mapping`, `Mapping`, `Mapping` | - | `dict(...)`, `None`, `None`, `...` |
| `(…).get (src/llm_wiki_engine/sourc…istorical_entity_semantics)` | - | - | - | - |
| `retired_entity_semantics` | `manifest: SyncManifest` | `ENTITY_RETIREMENT_INPUT_KEY`, `Mapping` | - | `...` |
| `read_entity_retirement_state` | `generation_inputs: Mapping[str, object]` | `ENTITY_RETIREMENT_INPUT_KEY`, `ENTITY_RETIREMENT_INPUT_KEY`, `Mapping`, `ENTITY_RETIREMENT_SCHEMA_VERSION`, `Mapping`, `PageKind`, `WikiSurfaceError`, `SyncManifestError` | `result[...]` | `{...}`, `result` |
| `isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | - | - | - | - |
| `set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | - | - | - | - |
| `set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | - | - | - | - |
| `SourceRetirementError` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | - | - | - | - |
| `SourceRetirementError` | - | - | - | - |
| `set (src/llm_wiki_engine/sourc…ad_entity_retirement_state)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| recorded_texts | historical_entity_semantics | 73 | `historical_entity_semantics(manifest, owner, retired=retired)` |
| historical_entity_semantics | (…).get (src/llm_wiki_engine/sourc…istorical_entity_semantics) | 221 | `(retired_entity_semantics(manifest) if retired is None else retired).get(owner)` |
| historical_entity_semantics | retired_entity_semantics | 221 | `retired_entity_semantics(manifest)` |
| retired_entity_semantics | read_entity_retirement_state | 207 | `read_entity_retirement_state(manifest.generation_inputs)` |
| read_entity_retirement_state | isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state) | 61 | `isinstance(value, Mapping)` |
| read_entity_retirement_state | set (src/llm_wiki_engine/sourc…ad_entity_retirement_state) | 61 | `set(value)` |
| read_entity_retirement_state | set (src/llm_wiki_engine/sourc…ad_entity_retirement_state) | 61 | `set(value)` |
| read_entity_retirement_state | SourceRetirementError | 62 | `SourceRetirementError('Invalid entity retirement record shape')` |
| read_entity_retirement_state | isinstance (src/llm_wiki_engine/sourc…ad_entity_retirement_state) | 63 | `isinstance(value[...], Mapping)` |
| read_entity_retirement_state | SourceRetirementError | 64 | `SourceRetirementError('Unsupported entity retirement schema or pages')` |
| read_entity_retirement_state | set (src/llm_wiki_engine/sourc…ad_entity_retirement_state) | 66 | `set(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `keys.add` | `read_entity_retirement_state` | 77 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `historical_entity_semantics` | `(retired_entity_semantics(manifest) if retired is None else retired).get` | 221 |
| external_call | `read_entity_retirement_state` | `isinstance` | 61 |
| external_call | `read_entity_retirement_state` | `isinstance` | 63 |
| step_limit | `recorded_texts` | `first 12 steps` | 0 |
| truncated_flow | `recorded_texts` | `depth limit` | 0 |

## Behavior

This flow starts at `recorded_texts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

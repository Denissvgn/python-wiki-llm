# page_before

**Entry point:** `page_before` (`api`)
**Source:** [merged_pages](../modules/merged_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [merged_pages](../modules/merged_pages.md), [page_custody](../modules/page_custody.md), [source_retirement](../modules/source_retirement.md), and 3 more

**Complete modules touched:**

- [described_pages](../modules/described_pages.md)
- [merged_pages](../modules/merged_pages.md)
- [page_custody](../modules/page_custody.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as page_before
    participant p1 as continued_definitions
    participant p2 as recorded_texts
    participant p3 as are_unrelated
    participant p4 as declaration
    participant p5 as _match
    participant p6 as historical_entity_semantics
    participant p7 as retired_entity_semantics
    participant p8 as read_entity_retirement_state
    participant p9 as canonical_path
    participant p10 as ManifestPageSource.from_payload
    participant p11 as _Traits
    participant p12 as _summaries
    participant p13 as _described
    participant p14 as _members
    participant p15 as _cheapest
    participant p16 as _as_numbers
    participant p17 as SourceRetirementError
    participant p18 as portable_path_key
    participant p19 as _entry_for
    participant p20 as _mapping_value
    participant p21 as _validate_page_id
    participant p22 as _validate_exact_keys
    participant p23 as ManifestPageSource
    participant p24 as WikiSurfaceError
    participant p25 as SyncManifestError
    participant p26 as any (src/llm_wiki_cli/services…rged_pages.py:page_before)
    participant p27 as manifest.sources.get(…).get(…).count
    participant p28 as manifest.sources.get(…).get (src/llm_wiki_cli/services…rged_pages.py:page_before)
    participant p29 as manifest.sources.get (src/llm_wiki_cli/services…rged_pages.py:page_before)
    participant p30 as before.page_source_mappings.get
    p0->>p1: continued_definitions
    p0->>p2: recorded_texts
    p0->>p3: are_unrelated
    p0->>p4: declaration
    p1->>p5: _match
    p2->>p6: historical_entity_semantics
    p6->>p7: retired_entity_semantics
    p7->>p8: read_entity_retirement_state
    p8->>p9: canonical_path
    p8->>p10: ManifestPageSource.from_payload
    p3->>p11: _Traits
    p3->>p12: _summaries
    p3->>p13: _described
    p3->>p14: _members
    p5->>p15: _cheapest
    p5->>p16: _as_numbers
    p8->>p17: SourceRetirementError
    p8->>p18: portable_path_key
    p9->>p19: _entry_for
    p10->>p20: _mapping_value
    p9->>p21: _validate_page_id
    p10->>p22: _validate_exact_keys
    p10->>p23: ManifestPageSource
    p9->>p24: WikiSurfaceError
    p10->>p25: SyncManifestError
    p0-->>p26: any (src/llm_wiki_cli/services…rged_pages.py:page_before)(...)
    p0-->>p27: manifest.sources.get(…).get(…).count(name)
    p0-->>p28: manifest.sources.get(…).get (src/llm_wiki_cli/services…rged_pages.py:page_before)('entities', [...])
    p0-->>p29: manifest.sources.get (src/llm_wiki_cli/services…rged_pages.py:page_before)(source, {...})
    p0-->>p30: before.page_source_mappings.get(path)
```

> Call sequence diagram shows 30 of 153 interactions; 123 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 62 (61 omitted); unresolved 4 of 58 (54 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/merged_pages.py:page_before` | 1 | - | unresolved | 5 |
| `src/llm_wiki_cli/services/page_custody.py:_match` | 11 | - | unresolved | 7 |
| `src/llm_wiki_cli/services/page_custody.py:_match` | 11 | - | external | 12 |
| `src/llm_wiki_cli/services/page_custody.py:_cheapest` | 30 | - | external | 8 |
| `src/llm_wiki_cli/services/page_custody.py:_as_numbers` | 39 | - | external | 5 |
| `src/llm_wiki_cli/services/page_custody.py:continued_definitions` | 10 | - | unresolved | 2 |
| `src/llm_wiki_engine/source_retirement.py:historical_entity_semantics` | 52 | - | unresolved | 8 |
| `src/llm_wiki_engine/source_retirement.py:read_entity_retirement_state` | 55 | - | external | 21 |
> Omission summary shows 8 of 26 groups; 18 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 34; effect analysis evaluated: 20, partial: 1, unavailable: 13. Counts include steps omitted from the displayed trace.

Collector observations for 21 source steps with known totals: observed: 108, emitted: 105, omitted: 3. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `page_before` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `declaration` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `any (src/llm_wiki_cli/services…rged_pages.py:page_before)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `manifest.sources.get(…).get(…).count` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `manifest.sources.get(…).get (src/llm_wiki_cli/services…rged_pages.py:page_before)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `manifest.sources.get (src/llm_wiki_cli/services…rged_pages.py:page_before)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `before.page_source_mappings.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `before.page_source_mappings.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `continued_definitions(…).get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `continued_definitions` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_match` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `item.changes` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. page_before"]
    s2["2. declaration"]
    s3["3. any (src/llm_wiki_cli/services…rged_pages.py:page_before)"]
    s4["4. manifest.sources.get(…).get(…).count"]
    s5["5. manifest.sources.get(…).get (src/llm_wiki_cli/services…rged_pages.py:page_before)"]
    s6["6. manifest.sources.get (src/llm_wiki_cli/services…rged_pages.py:page_before)"]
    s7["7. before.page_source_mappings.get"]
    s8["8. before.page_source_mappings.items"]
    s9["9. continued_definitions(…).get"]
    s10["10. continued_definitions"]
    s11["11. _match"]
    s12["12. item.changes"]
    s1 -->|"declaration(owner)"| s2
    s1 -. "any (src/llm_wiki_cli/services…rged_pages.py:page_before)(...)" .-> s3
    s1 -. "manifest.sources.get(…).get(…).count(name)" .-> s4
    s1 -. "manifest.sources.get(…).get (src/llm_wiki_cli/services…rged_pages.py:page_before)('entities', [...])" .-> s5
    s1 -. "manifest.sources.get (src/llm_wiki_cli/services…rged_pages.py:page_before)(source, {...})" .-> s6
    s1 -. "before.page_source_mappings.get(path)" .-> s7
    s1 -. "before.page_source_mappings.items(data not statically known)" .-> s8
    s1 -. "continued_definitions(…).get(owner)" .-> s9
    s1 -->|"continued_definitions(before, state, source, name)"| s10
    s10 -->|"_match(definitions(...), definitions(...), [...])"| s11
    s11 -. "item.changes(known)" .-> s12
    b0["mutation unchanged.add"]
    s11 -. "mutation unchanged.add" .-> b0
    click s1 "../modules/merged_pages.md"
    click s2 "../modules/described_pages.md"
    click s10 "../modules/page_custody.md"
    click s11 "../modules/page_custody.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `page_before` | `path: str`, `state: SyncManifest`, `owner: ManifestPageSource`, `before: SyncManifest` | - | - | `...`, `pages.get(...)`, `pages[...]`, `None`, `...` |
| `declaration` | `owner: ManifestPageSource` | - | - | `(...)` |
| `any (src/llm_wiki_cli/services…rged_pages.py:page_before)` | - | - | - | - |
| `manifest.sources.get(…).get(…).count` | - | - | - | - |
| `manifest.sources.get(…).get (src/llm_wiki_cli/services…rged_pages.py:page_before)` | - | - | - | - |
| `manifest.sources.get (src/llm_wiki_cli/services…rged_pages.py:page_before)` | - | - | - | - |
| `before.page_source_mappings.get` | - | - | - | - |
| `before.page_source_mappings.items` | - | - | - | - |
| `continued_definitions(…).get` | - | - | - | - |
| `continued_definitions` | `earlier: SyncManifest`, `later: SyncManifest`, `source: str`, `name: str` | - | - | `_match(...)` |
| `_match` | `current: list[_Definition]`, `recorded: list[_Definition]`, `revivable: list[_Definition]`, `moved: bool` | `inf` | `kept[...]` | `...` |
| `item.changes` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| page_before | declaration | 640 | `declaration(owner)` |
| page_before | any (src/llm_wiki_cli/services…rged_pages.py:page_before) | 641 | `any(...)` |
| page_before | manifest.sources.get(…).get(…).count | 641 | `manifest.sources.get(source, {}).get('entities', []).count(name)` |
| page_before | manifest.sources.get(…).get (src/llm_wiki_cli/services…rged_pages.py:page_before) | 641 | `manifest.sources.get(source, {}).get('entities', [...])` |
| page_before | manifest.sources.get (src/llm_wiki_cli/services…rged_pages.py:page_before) | 641 | `manifest.sources.get(source, {...})` |
| page_before | before.page_source_mappings.get | 642 | `before.page_source_mappings.get(path)` |
| page_before | before.page_source_mappings.items | 644 | `before.page_source_mappings.items(data not statically known)` |
| page_before | continued_definitions(…).get | 646 | `continued_definitions(before, state, source, name).get(owner)` |
| page_before | continued_definitions | 646 | `continued_definitions(before, state, source, name)` |
| continued_definitions | _match | 528 | `_match(definitions(...), definitions(...), [...])` |
| _match | item.changes | 450 | `item.changes(known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `unchanged.add` | `_match` | 462 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `page_before` | `any` | 641 |
| unresolved_call | `page_before` | `manifest.sources.get(source, {}).get('entities', []).count` | 641 |
| unresolved_call | `page_before` | `manifest.sources.get(source, {}).get` | 641 |
| unresolved_call | `page_before` | `manifest.sources.get` | 641 |
| unresolved_call | `page_before` | `before.page_source_mappings.get` | 642 |
| unresolved_call | `page_before` | `before.page_source_mappings.items` | 644 |
| unresolved_call | `page_before` | `continued_definitions(before, state, source, name).get` | 646 |
| unresolved_call | `_match` | `item.changes` | 450 |
| step_limit | `page_before` | `first 12 steps` | 0 |
| truncated_flow | `page_before` | `depth limit` | 0 |

## Behavior

This flow starts at `page_before` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# trace_page_custody

**Entry point:** `trace_page_custody` (`api`)
**Source:** [page_custody](../modules/page_custody.md)
**Modules touched:** [pack_interfaces](../modules/pack_interfaces.md), [page_custody](../modules/page_custody.md), [source_retirement](../modules/source_retirement.md), [sync_manifest](../modules/sync_manifest.md), and 2 more

**Complete modules touched:**

- [pack_interfaces](../modules/pack_interfaces.md)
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
    participant p0 as trace_page_custody
    participant p1 as _entity_origins
    participant p2 as _moved_groups
    participant p3 as _retained_pages
    participant p4 as _Recorded
    participant p5 as _same_page_claimant
    participant p6 as PageCustody
    participant p7 as _match
    participant p8 as _entity_origins.<locals>.page_name
    participant p9 as _moved_files
    participant p10 as _other_names
    participant p11 as _page_name_from_source_path
    participant p12 as _page_component
    participant p13 as canonical_path
    participant p14 as generated_semantics_for_file
    participant p15 as _Traits.of_module
    participant p16 as _Traits.of
    participant p17 as portable_page_component
    participant p18 as _entry_for
    participant p19 as _descriptions
    participant p20 as _validate_page_id
    participant p21 as _safe_page_component
    participant p22 as _repeated_rows
    participant p23 as portable_page_component.<locals>.sanitize
    participant p24 as is_safe_page_id
    participant p25 as portable_path_key
    participant p26 as _language
    participant p27 as _records_by_name
    participant p28 as SourceRetirementError
    participant p29 as set (src/llm_wiki_cli/services…ustody.py:_entity_origins)
    participant p30 as pages.items
    p0->>p1: _entity_origins
    p0->>p2: _moved_groups
    p0->>p3: _retained_pages
    p0->>p4: _Recorded
    p0->>p5: _same_page_claimant
    p0->>p6: PageCustody
    p1->>p7: _match
    p1->>p8: _entity_origins.<locals>.page_name
    p2->>p9: _moved_files
    p3->>p10: _other_names
    p10->>p11: _page_name_from_source_path
    p8->>p12: _page_component
    p10->>p13: canonical_path
    p5->>p14: generated_semantics_for_file
    p5->>p15: _Traits.of_module
    p5->>p16: _Traits.of
    p12->>p17: portable_page_component
    p13->>p18: _entry_for
    p14->>p19: _descriptions
    p13->>p20: _validate_page_id
    p11->>p21: _safe_page_component
    p14->>p22: _repeated_rows
    p17->>p23: portable_page_component.<locals>.sanitize
    p20->>p24: is_safe_page_id
    p3->>p25: portable_path_key
    p2->>p26: _language
    p1->>p27: _records_by_name
    p3->>p28: SourceRetirementError
    p1-->>p29: set (src/llm_wiki_cli/services…ustody.py:_entity_origins)
    p0-->>p30: pages.items
```

> Call sequence diagram shows 30 of 331 interactions; 301 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 83 (82 omitted); unresolved 1 of 157 (156 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/page_custody.py:_entity_origins` | 3 | - | external | 4 |
| `src/llm_wiki_cli/services/page_custody.py:_entity_origins` | 3 | - | unresolved | 18 |
| `src/llm_wiki_cli/services/page_custody.py:_records_by_name` | 10 | - | external | 2 |
| `src/llm_wiki_cli/services/page_custody.py:_records_by_name` | 10 | - | unresolved | 2 |
| `src/llm_wiki_cli/services/page_custody.py:_entity_origins` | 3 | [src/llm_wiki_engine/sync_manifest.py](../modules/sync_manifest.md) | internal | 1 |
| `src/llm_wiki_cli/services/page_custody.py:_entity_origins` | 3 | [src/llm_wiki_cli/services/page_custody.py](../modules/page_custody.md) | internal | 5 |
| `src/llm_wiki_cli/services/page_custody.py:_same_page_claimant` | 17 | - | unresolved | 5 |
| `src/llm_wiki_cli/services/page_custody.py:_same_page_claimant` | 17 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 1 |
> Omission summary shows 8 of 77 groups; 69 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 92; effect analysis evaluated: 76, partial: 2, unavailable: 14. Counts include steps omitted from the displayed trace.

Collector observations for 78 source steps with known totals: observed: 277, emitted: 274, omitted: 3. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `trace_page_custody` | `available` | `partial` | `available` | `13` | `12` | `1` |
| `_Recorded` | `available` | `partial` | `available` | `16` | `14` | `2` |
| `_entity_origins` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `set (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `set (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `moves.values` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sorted (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `inventory.items (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_records_by_name(…).items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_records_by_name` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `defaultdict (src/llm_wiki_cli/services…stody.py:_records_by_name)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `data.get (src/llm_wiki_cli/services…stody.py:_records_by_name)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. trace_page_custody"]
    s2["2. _Recorded"]
    s3["3. _entity_origins"]
    s4["4. set (src/llm_wiki_cli/services…ustody.py:_entity_origins)"]
    s5["5. set (src/llm_wiki_cli/services…ustody.py:_entity_origins)"]
    s6["6. moves.values"]
    s7["7. sorted (src/llm_wiki_cli/services…ustody.py:_entity_origins)"]
    s8["8. inventory.items (src/llm_wiki_cli/services…ustody.py:_entity_origins)"]
    s9["9. _records_by_name(…).items"]
    s10["10. _records_by_name"]
    s11["11. defaultdict (src/llm_wiki_cli/services…stody.py:_records_by_name)"]
    s12["12. data.get (src/llm_wiki_cli/services…stody.py:_records_by_name)"]
    s1 -->|"_Recorded(manifest, prior, reserved, ...)"| s2
    s1 -->|"_entity_origins(recorded, prior, inventory, pages, _moved_groups(...))"| s3
    s3 -. "set (src/llm_wiki_cli/services…ustody.py:_entity_origins)(data not statically known)" .-> s4
    s3 -. "set (src/llm_wiki_cli/services…ustody.py:_entity_origins)(moves.values(...))" .-> s5
    s3 -. "moves.values(data not statically known)" .-> s6
    s3 -. "sorted (src/llm_wiki_cli/services…ustody.py:_entity_origins)(inventory.items(...))" .-> s7
    s3 -. "inventory.items (src/llm_wiki_cli/services…ustody.py:_entity_origins)(data not statically known)" .-> s8
    s3 -. "_records_by_name(…).items(data not statically known)" .-> s9
    s3 -->|"_records_by_name(data)"| s10
    s10 -. "defaultdict (src/llm_wiki_cli/services…stody.py:_records_by_name)(list)" .-> s11
    s10 -. "data.get (src/llm_wiki_cli/services…stody.py:_records_by_name)('classes', (...))" .-> s12
    b0["mutation origins.update"]
    s1 -. "mutation origins.update" .-> b0
    b1["mutation living.update"]
    s2 -. "mutation living.update" .-> b1
    b2["mutation used.add"]
    s3 -. "mutation used.add" .-> b2
    b3["mutation unknown.append"]
    s3 -. "mutation unknown.append" .-> b3
    b4["mutation origins.update"]
    s3 -. "mutation origins.update" .-> b4
    b5["mutation origins.update"]
    s3 -. "mutation origins.update" .-> b5
    click s1 "../modules/page_custody.md"
    click s2 "../modules/page_custody.md"
    click s3 "../modules/page_custody.md"
    click s10 "../modules/page_custody.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `trace_page_custody` | `manifest: SyncManifest`, `inventory: Mapping[str, Mapping]`, `prior: _Ownership`, `pages: Mapping[ManifestPageSource, str]`, `existing: Mapping[str, tuple[str, bool]]`, `source_content_hashes: Mapping[str, str] \| None`, `reserved: Set[str]`, `marked: Set[str]` | - | `origins[...]`, `origins[...]` | `PageCustody(...)` |
| `_Recorded` | `manifest: SyncManifest`, `prior: _Ownership`, `reserved: Set[str]`, `hashes: Mapping[str, str]` | `self.former` | `self.manifest`, `self.live`, `self.pages`, `self.gone`, `self.reserved`, `self.hashes`, `self.retired`, `self.former` | - |
| `_entity_origins` | `recorded: _Recorded`, `prior: _Ownership`, `inventory: Mapping[str, Mapping]`, `pages: Mapping[ManifestPageSource, str]`, `moves: Mapping[_Group, _Group]` | - | `origins[...]` | `origins` |
| `set (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | - | - | - | - |
| `set (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | - | - | - | - |
| `moves.values` | - | - | - | - |
| `sorted (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | - | - | - | - |
| `inventory.items (src/llm_wiki_cli/services…ustody.py:_entity_origins)` | - | - | - | - |
| `_records_by_name(…).items` | - | - | - | - |
| `_records_by_name` | `data: Mapping` | - | - | `records` |
| `defaultdict (src/llm_wiki_cli/services…stody.py:_records_by_name)` | - | - | - | - |
| `data.get (src/llm_wiki_cli/services…stody.py:_records_by_name)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| trace_page_custody | _Recorded | 763 | `_Recorded(manifest, prior, reserved, ...)` |
| trace_page_custody | _entity_origins | 764 | `_entity_origins(recorded, prior, inventory, pages, _moved_groups(...))` |
| _entity_origins | set (src/llm_wiki_cli/services…ustody.py:_entity_origins) | 617 | `set(data not statically known)` |
| _entity_origins | set (src/llm_wiki_cli/services…ustody.py:_entity_origins) | 618 | `set(moves.values(...))` |
| _entity_origins | moves.values | 618 | `moves.values(data not statically known)` |
| _entity_origins | sorted (src/llm_wiki_cli/services…ustody.py:_entity_origins) | 619 | `sorted(inventory.items(...))` |
| _entity_origins | inventory.items (src/llm_wiki_cli/services…ustody.py:_entity_origins) | 619 | `inventory.items(data not statically known)` |
| _entity_origins | _records_by_name(…).items | 620 | `_records_by_name(data).items(data not statically known)` |
| _entity_origins | _records_by_name | 620 | `_records_by_name(data)` |
| _records_by_name | defaultdict (src/llm_wiki_cli/services…stody.py:_records_by_name) | 231 | `defaultdict(list)` |
| _records_by_name | data.get (src/llm_wiki_cli/services…stody.py:_records_by_name) | 232 | `data.get('classes', (...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `origins.update` | `trace_page_custody` | 777 |
| mutation | `living.update` | `_Recorded` | 545 |
| mutation | `used.add` | `_entity_origins` | 636 |
| mutation | `unknown.append` | `_entity_origins` | 638 |
| mutation | `origins.update` | `_entity_origins` | 642 |
| mutation | `origins.update` | `_entity_origins` | 659 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_entity_origins` | `moves.values` | 618 |
| external_call | `_entity_origins` | `sorted` | 619 |
| unresolved_call | `_entity_origins` | `inventory.items` | 619 |
| unresolved_call | `_entity_origins` | `_records_by_name(data).items` | 620 |
| external_call | `_records_by_name` | `defaultdict` | 231 |
| unresolved_call | `_records_by_name` | `data.get` | 232 |
| step_limit | `trace_page_custody` | `first 12 steps` | 0 |
| truncated_flow | `trace_page_custody` | `depth limit` | 0 |

## Behavior

This flow starts at `trace_page_custody` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

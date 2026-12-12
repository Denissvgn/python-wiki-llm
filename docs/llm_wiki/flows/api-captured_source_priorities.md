# captured_source_priorities

**Entry point:** `captured_source_priorities` (`api`)
**Source:** [context_packet_builder](../modules/context_packet_builder.md)
**Modules touched:** [context_packet](../modules/context_packet.md), [context_packet_builder](../modules/context_packet_builder.md), [context_service](../modules/context_service.md), [domain_pack](../modules/domain_pack.md), and 1 more

**Complete modules touched:**

- [context_packet](../modules/context_packet.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_service](../modules/context_service.md)
- [domain_pack](../modules/domain_pack.md)
- [pack_interfaces](../modules/pack_interfaces.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as captured_source_priorities
    participant p1 as _classified_sources
    participant p2 as _thaw_json
    participant p3 as _apply_protocol_filters
    participant p4 as _captured_source_classification
    participant p5 as _build_import_graph
    participant p6 as context_related_sources
    participant p7 as current_pack
    participant p8 as _matches_module_filter
    participant p9 as _normalise_changed_paths
    participant p10 as _classify_files
    participant p11 as _qualified_type_name
    participant p12 as active_pack
    participant p13 as isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)
    participant p14 as inventory.items
    participant p15 as warnings.append
    participant p16 as str
    participant p17 as data.get
    participant p18 as value.items
    participant p19 as list (src/llm_wiki_cli/services…ured_source_classification)
    participant p20 as dict
    participant p21 as filepath.replace
    participant p22 as list (src/llm_wiki_cli/services…y:_normalise_changed_paths)
    participant p23 as set
    participant p24 as PurePosixPath(…).with_suffix(…).as_posix
    participant p25 as inventory.keys
    p0->>p1: _classified_sources
    p1->>p2: _thaw_json
    p1->>p3: _apply_protocol_filters
    p1->>p4: _captured_source_classification
    p4->>p5: _build_import_graph
    p5->>p6: context_related_sources
    p6->>p7: current_pack
    p3->>p8: _matches_module_filter
    p4->>p9: _normalise_changed_paths
    p4->>p10: _classify_files
    p6->>p11: _qualified_type_name
    p7->>p12: active_pack
    p2-->>p13: isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)(value, Mapping)
    p3-->>p14: inventory.items
    p4-->>p15: warnings.append('Could not get changed files from git. Treating all files as high priority.')
    p2-->>p16: str(key)
    p3-->>p17: data.get('language')
    p4-->>p15: warnings.append('No files changed in the last commit. Treating all files as high priority.')
    p2-->>p18: value.items
    p4-->>p19: list (src/llm_wiki_cli/services…ured_source_classification)(captured.changed_files)
    p2-->>p13: isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)(value, (...))
    p4-->>p20: dict(inventory)
    p4-->>p20: dict(inventory)
    p4-->>p19: list (src/llm_wiki_cli/services…ured_source_classification)(inventory)
    p8-->>p21: filepath.replace('\\', '/')
    p9-->>p22: list (src/llm_wiki_cli/services…y:_normalise_changed_paths)(inventory.keys(...))
    p10-->>p23: set(changed)
    p8-->>p24: PurePosixPath(…).with_suffix(…).as_posix
    p9-->>p25: inventory.keys
    p10-->>p23: set
```

> Call sequence diagram shows 30 of 49 interactions; 19 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 18 (8 omitted); unresolved 8 of 17 (9 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/context_packet.py:_thaw_json` | 3 | [src/llm_wiki_engine/context_packet.py](../modules/context_packet.md) | internal | 2 |
| `src/llm_wiki_cli/services/context_service.py:_matches_module_filter` | 13 | - | unresolved | 3 |
| `src/llm_wiki_cli/services/context_service.py:_matches_module_filter` | 13 | - | external | 4 |
| `src/llm_wiki_cli/services/context_service.py:_normalise_changed_paths` | 26 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/domain_pack.py:context_related_sources` | 36 | - | unresolved | 1 |
| `src/llm_wiki_cli/services/domain_pack.py:context_related_sources` | 36 | - | external | 2 |
| `src/llm_wiki_engine/pack_interfaces.py:_qualified_type_name` | 42 | - | external | 1 |
| `src/llm_wiki_cli/services/context_service.py:_classify_files` | 45 | - | unresolved | 1 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 15, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 63, emitted: 63, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. captured_source_priorities"]
    s2["2. _classified_sources"]
    s3["3. _thaw_json"]
    s4["4. isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)"]
    s5["5. str"]
    s6["6. _thaw_json"]
    s7["7. value.items"]
    s8["8. isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)"]
    s9["9. _thaw_json"]
    s10["10. _apply_protocol_filters"]
    s11["11. inventory.items"]
    s12["12. data.get"]
    s1 -->|"_classified_sources(captured, normalized, [...])"| s2
    s2 -->|"_thaw_json(captured.inventory)"| s3
    s3 -. "isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)(value, Mapping)" .-> s4
    s3 -. "str(key)" .-> s5
    s3 -->|"_thaw_json(child)"| s6
    s3 -. "value.items(data not statically known)" .-> s7
    s3 -. "isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)(value, (...))" .-> s8
    s3 -->|"_thaw_json(child)"| s9
    s2 -->|"_apply_protocol_filters(raw, normalized[...])"| s10
    s10 -. "inventory.items(data not statically known)" .-> s11
    s10 -. "data.get('language')" .-> s12
    click s1 "../modules/context_packet_builder.md"
    click s2 "../modules/context_packet_builder.md"
    click s3 "../modules/context_packet.md"
    click s6 "../modules/context_packet.md"
    click s9 "../modules/context_packet.md"
    click s10 "../modules/context_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `captured_source_priorities` | `captured: CapturedContextRead`, `normalized: Mapping[str, Any]` | - | - | `...` |
| `_classified_sources` | `captured: CapturedContextRead`, `normalized: Mapping[str, Any]`, `warnings: list[str]` | - | - | `(...)` |
| `_thaw_json` | `value: Any` | `Mapping` | - | `...`, `...`, `value` |
| `isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)` | - | - | - | - |
| `str` | - | - | - | - |
| `_thaw_json` | `value: Any` | `Mapping` | - | `...`, `...`, `value` |
| `value.items` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json)` | - | - | - | - |
| `_thaw_json` | `value: Any` | `Mapping` | - | `...`, `...`, `value` |
| `_apply_protocol_filters` | `inventory: dict`, `filters: dict` | - | `result[...]` | `inventory`, `result` |
| `inventory.items` | - | - | - | - |
| `data.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| captured_source_priorities | _classified_sources | 1102 | `_classified_sources(captured, normalized, [...])` |
| _classified_sources | _thaw_json | 1093 | `_thaw_json(captured.inventory)` |
| _thaw_json | isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json) | 3210 | `isinstance(value, Mapping)` |
| _thaw_json | str | 3211 | `str(key)` |
| _thaw_json | _thaw_json | 3211 | `_thaw_json(child)` |
| _thaw_json | value.items | 3211 | `value.items(data not statically known)` |
| _thaw_json | isinstance (src/llm_wiki_engine/context_packet.py:_thaw_json) | 3212 | `isinstance(value, (...))` |
| _thaw_json | _thaw_json | 3213 | `_thaw_json(child)` |
| _classified_sources | _apply_protocol_filters | 1094 | `context_service._apply_protocol_filters(raw, normalized[...])` |
| _apply_protocol_filters | inventory.items | 1039 | `inventory.items(data not statically known)` |
| _apply_protocol_filters | data.get | 1040 | `data.get('language')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_thaw_json` | `isinstance` | 3210 |
| unresolved_call | `_thaw_json` | `value.items` | 3211 |
| external_call | `_thaw_json` | `isinstance` | 3212 |
| unresolved_call | `_apply_protocol_filters` | `inventory.items` | 1039 |
| unresolved_call | `_apply_protocol_filters` | `data.get` | 1040 |
| step_limit | `captured_source_priorities` | `first 12 steps` | 0 |
| truncated_flow | `captured_source_priorities` | `depth limit` | 0 |

## Behavior

This flow starts at `captured_source_priorities` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

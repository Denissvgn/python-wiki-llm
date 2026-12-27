# current_infrastructure_bases

**Entry point:** `current_infrastructure_bases` (`api`)
**Source:** [infrastructure_sync](../modules/infrastructure_sync.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [infrastructure_inventory](../modules/infrastructure_inventory.md), [infrastructure_state](../modules/infrastructure_state.md), and 3 more

**Complete modules touched:**

- [canonical_json](../modules/canonical_json.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_state](../modules/infrastructure_state.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [validation](../modules/validation.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as current_infrastructure_bases
    participant p1 as build_infrastructure_page_map
    participant p2 as build_infrastructure_observation_basis
    participant p3 as _source_hash
    participant p4 as _observation_hash
    participant p5 as _validate_source_path
    participant p6 as _validate_hash
    participant p7 as _validate_extractor_ref
    participant p8 as infrastructure_page_names
    participant p9 as require_repository_relative_path
    participant p10 as require_sha256
    participant p11 as require_string
    participant p12 as hash_json
    participant p13 as compact_bytes
    participant p14 as require_trimmed_text
    participant p15 as require_portable_relative_path
    participant p16 as require_nonempty_text
    participant p17 as _default_path_error
    participant p18 as _check_path_collision
    participant p19 as require_portable_path_component
    participant p20 as infrastructure_page_name
    participant p21 as is_valid_sha256
    participant p22 as InfrastructureSyncError
    participant p23 as ConceptObservationBasis
    participant p24 as sha256_digest
    participant p25 as _syntax_key
    participant p26 as _validation_error
    participant p27 as _known_syntax
    participant p28 as _remember_syntax
    participant p29 as sorted (src/llm_wiki_cli/services…rent_infrastructure_bases)
    participant p30 as inventory.items
    p0->>p1: build_infrastructure_page_map
    p0->>p2: build_infrastructure_observation_basis
    p0->>p3: _source_hash
    p0->>p4: _observation_hash
    p2->>p5: _validate_source_path
    p2->>p6: _validate_hash
    p2->>p7: _validate_extractor_ref
    p1->>p8: infrastructure_page_names
    p5->>p9: require_repository_relative_path
    p6->>p10: require_sha256
    p7->>p11: require_string
    p8->>p12: hash_json
    p12->>p13: compact_bytes
    p10->>p14: require_trimmed_text
    p9->>p15: require_portable_relative_path
    p14->>p16: require_nonempty_text
    p15->>p17: _default_path_error
    p15->>p18: _check_path_collision
    p15->>p19: require_portable_path_component
    p1->>p20: infrastructure_page_name
    p3->>p21: is_valid_sha256
    p3->>p22: InfrastructureSyncError
    p2->>p23: ConceptObservationBasis
    p12->>p24: sha256_digest
    p9->>p25: _syntax_key
    p10->>p26: _validation_error
    p9->>p27: _known_syntax
    p9->>p28: _remember_syntax
    p0-->>p29: sorted (src/llm_wiki_cli/services…rent_infrastructure_bases)(inventory.items(...))
    p0-->>p30: inventory.items
```

> Call sequence diagram shows 30 of 142 interactions; 112 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 42 (41 omitted); unresolved 1 of 42 (41 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/infrastructure_sync.py:build_infrastructure_page_map` | 2 | - | external | 3 |
| `src/llm_wiki_cli/services/infrastructure_inventory.py:infrastructure_page_name` | 4 | - | unresolved | 3 |
| `src/llm_wiki_cli/services/infrastructure_sync.py:build_infrastructure_page_map` | 2 | - | unresolved | 3 |
| `src/llm_wiki_cli/services/infrastructure_sync.py:infrastructure_page_names` | 13 | [src/llm_wiki_cli/services/infrastructure_inventory.py](../modules/infrastructure_inventory.md) | internal | 1 |
| `src/llm_wiki_cli/services/infrastructure_sync.py:infrastructure_page_names` | 13 | - | unresolved | 1 |
| `src/llm_wiki_engine/canonical_json.py:sha256_digest` | 17 | - | unresolved | 1 |
| `src/llm_wiki_engine/canonical_json.py:sha256_digest` | 17 | - | external | 1 |
| `src/llm_wiki_engine/canonical_json.py:compact_bytes` | 20 | - | unresolved | 1 |
> Omission summary shows 8 of 47 groups; 39 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 59; effect analysis evaluated: 47, partial: 3, unavailable: 9. Counts include steps omitted from the displayed trace.

Collector observations for 50 source steps with known totals: observed: 202, emitted: 187, omitted: 15. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `current_infrastructure_bases` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `build_infrastructure_page_map` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `infrastructure_page_name` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `source_path.replace(…).replace(…).replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `source_path.replace(…).replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `source_path.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `by_stem.setdefault(…).append` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `by_stem.setdefault` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `by_stem.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…d_infrastructure_page_map)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. current_infrastructure_bases"]
    s2["2. build_infrastructure_page_map"]
    s3["3. sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)"]
    s4["4. infrastructure_page_name"]
    s5["5. source_path.replace(…).replace(…).replace"]
    s6["6. source_path.replace(…).replace"]
    s7["7. source_path.replace"]
    s8["8. by_stem.setdefault(…).append"]
    s9["9. by_stem.setdefault"]
    s10["10. sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)"]
    s11["11. by_stem.items"]
    s12["12. len (src/llm_wiki_cli/services…d_infrastructure_page_map)"]
    s1 -->|"build_infrastructure_page_map(inventory)"| s2
    s2 -. "sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)(source_paths)" .-> s3
    s2 -->|"infrastructure_page_name(source_path)"| s4
    s4 -. "source_path.replace(…).replace(…).replace('.', '_')" .-> s5
    s4 -. "source_path.replace(…).replace('/', '_')" .-> s6
    s4 -. "source_path.replace('\\', '/')" .-> s7
    s2 -. "by_stem.setdefault(…).append(source_path)" .-> s8
    s2 -. "by_stem.setdefault(stem, [...])" .-> s9
    s2 -. "sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)(by_stem.items(...))" .-> s10
    s2 -. "by_stem.items(data not statically known)" .-> s11
    s2 -. "len (src/llm_wiki_cli/services…d_infrastructure_page_map)(grouped_paths)" .-> s12
    click s1 "../modules/infrastructure_sync.md"
    click s2 "../modules/infrastructure_sync.md"
    click s4 "../modules/infrastructure_inventory.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `current_infrastructure_bases` | `snapshot: SourceSnapshot`, `inventory: Mapping[str, Mapping[str, object]]` | `INFRASTRUCTURE_EXTRACTOR_REF` | - | `...` |
| `build_infrastructure_page_map` | `source_paths: Mapping[str, object] \| tuple[str, ...] \| list[str] \| set[str]` | - | `result[...]` | `result` |
| `sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)` | - | - | - | - |
| `infrastructure_page_name` | `source_path: str` | - | - | `...` |
| `source_path.replace(…).replace(…).replace` | - | - | - | - |
| `source_path.replace(…).replace` | - | - | - | - |
| `source_path.replace` | - | - | - | - |
| `by_stem.setdefault(…).append` | - | - | - | - |
| `by_stem.setdefault` | - | - | - | - |
| `sorted (src/llm_wiki_cli/services…d_infrastructure_page_map)` | - | - | - | - |
| `by_stem.items` | - | - | - | - |
| `len (src/llm_wiki_cli/services…d_infrastructure_page_map)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| current_infrastructure_bases | build_infrastructure_page_map | 119 | `build_infrastructure_page_map(inventory)` |
| build_infrastructure_page_map | sorted (src/llm_wiki_cli/services…d_infrastructure_page_map) | 44 | `sorted(source_paths)` |
| build_infrastructure_page_map | infrastructure_page_name | 47 | `infrastructure_page_name(source_path)` |
| infrastructure_page_name | source_path.replace(…).replace(…).replace | 31 | `source_path.replace('\\', '/').replace('/', '_').replace('.', '_')` |
| infrastructure_page_name | source_path.replace(…).replace | 31 | `source_path.replace('\\', '/').replace('/', '_')` |
| infrastructure_page_name | source_path.replace | 31 | `source_path.replace('\\', '/')` |
| build_infrastructure_page_map | by_stem.setdefault(…).append | 48 | `by_stem.setdefault(stem, []).append(source_path)` |
| build_infrastructure_page_map | by_stem.setdefault | 48 | `by_stem.setdefault(stem, [...])` |
| build_infrastructure_page_map | sorted (src/llm_wiki_cli/services…d_infrastructure_page_map) | 50 | `sorted(by_stem.items(...))` |
| build_infrastructure_page_map | by_stem.items | 50 | `by_stem.items(data not statically known)` |
| build_infrastructure_page_map | len (src/llm_wiki_cli/services…d_infrastructure_page_map) | 51 | `len(grouped_paths)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `build_infrastructure_page_map` | `sorted` | 44 |
| unresolved_call | `infrastructure_page_name` | `source_path.replace('\\', '/').replace('/', '_').replace` | 31 |
| unresolved_call | `infrastructure_page_name` | `source_path.replace('\\', '/').replace` | 31 |
| unresolved_call | `infrastructure_page_name` | `source_path.replace` | 31 |
| unresolved_call | `build_infrastructure_page_map` | `by_stem.setdefault(stem, []).append` | 48 |
| unresolved_call | `build_infrastructure_page_map` | `by_stem.setdefault` | 48 |
| external_call | `build_infrastructure_page_map` | `sorted` | 50 |
| unresolved_call | `build_infrastructure_page_map` | `by_stem.items` | 50 |
| step_limit | `current_infrastructure_bases` | `first 12 steps` | 0 |
| truncated_flow | `current_infrastructure_bases` | `depth limit` | 0 |

## Behavior

This flow starts at `current_infrastructure_bases` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

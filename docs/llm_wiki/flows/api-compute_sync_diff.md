# compute_sync_diff

**Entry point:** `compute_sync_diff` (`api`)
**Source:** [sync_analysis](../modules/sync_analysis.md)
**Modules touched:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [canonical_json](../modules/canonical_json.md), [domain_pack](../modules/domain_pack.md), [knowledge_evidence](../modules/knowledge_evidence.md), and 5 more

**Complete modules touched:**

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [canonical_json](../modules/canonical_json.md)
- [domain_pack](../modules/domain_pack.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [page_custody](../modules/page_custody.md)
- [sync_analysis](../modules/sync_analysis.md)
- [sync_ownership](../modules/sync_ownership.md)
- [validation](../modules/validation.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as compute_sync_diff
    participant p1 as _recorded_entity_pages
    participant p2 as moved_classes
    participant p3 as hash_file
    participant p4 as semantic_hash_for_file
    participant p5 as build_entity_page_map
    participant p6 as SyncDiff
    participant p7 as build_module_page_map
    participant p8 as _module_name_from_path
    participant p9 as _page_name_for_module
    participant p10 as build_entity_occurrence_page_map
    participant p11 as _moved_groups
    participant p12 as without_line_metadata
    participant p13 as _page_name_for_entity
    participant p14 as _safe_page_component
    participant p15 as _moved_files
    participant p16 as portable_page_component
    participant p17 as current_pack
    participant p18 as portable_page_component.<locals>.sanitize
    participant p19 as _RecordedEntityPages
    participant p20 as sha256_digest
    participant p21 as _legacy_entity_page_map
    participant p22 as SyncOwnershipError
    participant p23 as _language
    participant p24 as _exclusive
    participant p25 as _moved_files.<locals>.traits
    participant p26 as active_pack
    participant p27 as is_portable_path_component
    participant p28 as sorted (src/llm_wiki_cli/services…ysis.py:compute_sync_diff)
    participant p29 as diff.moved_entities.items
    participant p30 as recorded_pages.resolve
    p0->>p1: _recorded_entity_pages
    p0->>p2: moved_classes
    p0->>p3: hash_file
    p0->>p4: semantic_hash_for_file
    p0->>p5: build_entity_page_map
    p0->>p6: SyncDiff
    p0->>p7: build_module_page_map
    p0->>p8: _module_name_from_path
    p0->>p9: _page_name_for_module
    p0->>p10: build_entity_occurrence_page_map
    p2->>p11: _moved_groups
    p4->>p12: without_line_metadata
    p1->>p13: _page_name_for_entity
    p13->>p14: _safe_page_component
    p11->>p15: _moved_files
    p14->>p16: portable_page_component
    p7->>p17: current_pack
    p16->>p18: portable_page_component.<locals>.sanitize
    p1->>p19: _RecordedEntityPages
    p3->>p20: sha256_digest
    p5->>p21: _legacy_entity_page_map
    p1->>p22: SyncOwnershipError
    p11->>p23: _language
    p15->>p24: _exclusive
    p15->>p25: _moved_files.<locals>.traits
    p17->>p26: active_pack
    p18->>p27: is_portable_path_component
    p0-->>p28: sorted (src/llm_wiki_cli/services…ysis.py:compute_sync_diff)(inventory.items(...))
    p0-->>p29: diff.moved_entities.items
    p0-->>p30: recorded_pages.resolve((...))
```

> Call sequence diagram shows 30 of 169 interactions; 139 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 47 (46 omitted); unresolved 2 of 81 (79 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/sync_analysis.py:_recorded_entity_pages` | 3 | - | external | 12 |
| `src/llm_wiki_cli/services/sync_analysis.py:_recorded_entity_pages` | 3 | - | unresolved | 14 |
| `src/llm_wiki_cli/services/sync_analysis.py:_recorded_entity_pages` | 3 | [src/llm_wiki_engine/sync_ownership.py](../modules/sync_ownership.md) | internal | 1 |
| `src/llm_wiki_engine/validation.py:portable_page_component.<locals>.sanitize` | 36 | - | unresolved | 6 |
| `src/llm_wiki_engine/validation.py:portable_page_component.<locals>.sanitize` | 36 | - | external | 3 |
| `src/llm_wiki_engine/validation.py:portable_page_component` | 35 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 1 |
| `src/llm_wiki_cli/services/page_custody.py:_moved_groups` | 49 | - | external | 7 |
| `src/llm_wiki_cli/services/page_custody.py:_moved_groups` | 49 | - | unresolved | 19 |
> Omission summary shows 8 of 41 groups; 33 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 42; effect analysis evaluated: 38, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 38 source steps with known totals: observed: 117, emitted: 117, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `compute_sync_diff` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `SyncDiff` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_recorded_entity_pages` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_RecordedEntityPages` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `Counter (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. compute_sync_diff"]
    s2["2. SyncDiff"]
    s3["3. _recorded_entity_pages"]
    s4["4. _RecordedEntityPages"]
    s5["5. Counter (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s6["6. info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s7["7. manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s8["8. sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s9["9. manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s10["10. info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s11["11. isinstance (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s12["12. sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)"]
    s1 -->|"SyncDiff(data not statically known)"| s2
    s1 -->|"_recorded_entity_pages(manifest)"| s3
    s3 -->|"_RecordedEntityPages(data not statically known)"| s4
    s3 -. "Counter (src/llm_wiki_cli/services…py:_recorded_entity_pages)(info.get(...))" .-> s5
    s3 -. "info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)('entities', [...])" .-> s6
    s3 -. "manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)(data not statically known)" .-> s7
    s3 -. "sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)(manifest.sources.items(...))" .-> s8
    s3 -. "manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)(data not statically known)" .-> s9
    s3 -. "info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)('entity_pages')" .-> s10
    s3 -. "isinstance (src/llm_wiki_cli/services…py:_recorded_entity_pages)(entity_pages, Mapping)" .-> s11
    s3 -. "sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)(entity_pages.items(...))" .-> s12
    b0["mutation diff.new_files.append"]
    s1 -. "mutation diff.new_files.append" .-> b0
    b1["mutation diff.unchanged_files.append"]
    s1 -. "mutation diff.unchanged_files.append" .-> b1
    b2["mutation diff.metadata_only_files.append"]
    s1 -. "mutation diff.metadata_only_files.append" .-> b2
    b3["mutation diff.changed_files.append"]
    s1 -. "mutation diff.changed_files.append" .-> b3
    b4["mutation diff.removed_files.append"]
    s1 -. "mutation diff.removed_files.append" .-> b4
    b5["mutation recorded.add"]
    s3 -. "mutation recorded.add" .-> b5
    click s1 "../modules/sync_analysis.md"
    click s2 "../modules/sync_analysis.md"
    click s3 "../modules/sync_analysis.md"
    click s4 "../modules/sync_analysis.md"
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
| `compute_sync_diff` | `manifest: SyncManifest`, `inventory: dict`, `src_dir: str`, `entity_page_cache: dict[tuple[str, str], str] \| None`, `module_page_map: dict[str, str] \| None`, `source_content_hashes: Mapping[str, str] \| None` | - | `diff.moved_entities`, `diff.renamed_module_pages[...]`, `seen[...]` | `diff` |
| `SyncDiff` | - | - | - | - |
| `_recorded_entity_pages` | `manifest: SyncManifest` | `Mapping`, `Mapping` | - | `recorded` |
| `_RecordedEntityPages` | - | - | - | - |
| `Counter (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |
| `info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |
| `manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |
| `sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |
| `manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |
| `info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |
| `isinstance (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |
| `sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| compute_sync_diff | SyncDiff | 200 | `SyncDiff(data not statically known)` |
| compute_sync_diff | _recorded_entity_pages | 201 | `_recorded_entity_pages(manifest)` |
| _recorded_entity_pages | _RecordedEntityPages | 74 | `_RecordedEntityPages(data not statically known)` |
| _recorded_entity_pages | Counter (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 76 | `Counter(info.get(...))` |
| _recorded_entity_pages | info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 76 | `info.get('entities', [...])` |
| _recorded_entity_pages | manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 77 | `manifest.sources.items(data not statically known)` |
| _recorded_entity_pages | sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 94 | `sorted(manifest.sources.items(...))` |
| _recorded_entity_pages | manifest.sources.items (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 94 | `manifest.sources.items(data not statically known)` |
| _recorded_entity_pages | info.get (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 95 | `info.get('entity_pages')` |
| _recorded_entity_pages | isinstance (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 96 | `isinstance(entity_pages, Mapping)` |
| _recorded_entity_pages | sorted (src/llm_wiki_cli/services…py:_recorded_entity_pages) | 97 | `sorted(entity_pages.items(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `diff.new_files.append` | `compute_sync_diff` | 209 |
| mutation | `diff.unchanged_files.append` | `compute_sync_diff` | 217 |
| mutation | `diff.metadata_only_files.append` | `compute_sync_diff` | 221 |
| mutation | `diff.changed_files.append` | `compute_sync_diff` | 223 |
| mutation | `diff.removed_files.append` | `compute_sync_diff` | 227 |
| mutation | `recorded.add` | `_recorded_entity_pages` | 131 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_recorded_entity_pages` | `Counter` | 76 |
| unresolved_call | `_recorded_entity_pages` | `info.get` | 76 |
| unresolved_call | `_recorded_entity_pages` | `manifest.sources.items` | 77 |
| external_call | `_recorded_entity_pages` | `sorted` | 94 |
| unresolved_call | `_recorded_entity_pages` | `manifest.sources.items` | 94 |
| unresolved_call | `_recorded_entity_pages` | `info.get` | 95 |
| external_call | `_recorded_entity_pages` | `isinstance` | 96 |
| external_call | `_recorded_entity_pages` | `sorted` | 97 |
| step_limit | `compute_sync_diff` | `first 12 steps` | 0 |
| truncated_flow | `compute_sync_diff` | `depth limit` | 0 |

## Behavior

This flow starts at `compute_sync_diff` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

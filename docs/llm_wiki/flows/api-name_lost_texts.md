# name_lost_texts

**Entry point:** `name_lost_texts` (`api`)
**Source:** [merged_surfaces](../modules/merged_surfaces.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [io](../modules/io.md), [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md), and 4 more

**Complete modules touched:**

- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as name_lost_texts
    participant p1 as _Page.read
    participant p2 as _page_of_function
    participant p3 as _has_words
    participant p4 as _sources
    participant p5 as _read
    participant p6 as page_text
    participant p7 as has_text
    participant p8 as has_generated_surface_shape
    participant p9 as has_open_conflict
    participant p10 as has_neutral_generated_behavior
    participant p11 as section_body
    participant p12 as exact_section_body
    participant p13 as decode_markdown_bytes
    participant p14 as mask_fenced_code_blocks
    participant p15 as _found_on
    participant p16 as _markdown_lines
    participant p17 as _exact_section
    participant p18 as section_bounds
    participant p19 as _level_two_bounds
    participant p20 as PageKind
    participant p21 as _Page
    participant p22 as normalize_markdown
    participant p23 as _divided
    participant p24 as _changed_lines
    participant p25 as _fence_marker
    participant p26 as MarkdownEncodingError
    participant p27 as _mask_line
    participant p28 as split_table_row
    participant p29 as sorted
    participant p30 as commits.read (src/llm_wiki_cli/services…rfaces.py:name_lost_texts)
    p0->>p1: _Page.read
    p0->>p2: _page_of_function
    p0->>p3: _has_words
    p0->>p4: _sources
    p0->>p5: _read
    p0->>p6: page_text
    p3->>p7: has_text
    p1->>p8: has_generated_surface_shape
    p1->>p9: has_open_conflict
    p1->>p10: has_neutral_generated_behavior
    p8->>p11: section_body
    p10->>p12: exact_section_body
    p6->>p13: decode_markdown_bytes
    p9->>p14: mask_fenced_code_blocks
    p7->>p15: _found_on
    p11->>p16: _markdown_lines
    p12->>p17: _exact_section
    p11->>p18: section_bounds
    p18->>p19: _level_two_bounds
    p1->>p20: PageKind
    p1->>p21: _Page
    p6->>p22: normalize_markdown
    p9->>p23: _divided
    p7->>p24: _changed_lines
    p14->>p25: _fence_marker
    p13->>p26: MarkdownEncodingError
    p14->>p27: _mask_line
    p15->>p28: split_table_row
    p0-->>p29: sorted(...)
    p0-->>p30: commits.read (src/llm_wiki_cli/services…rfaces.py:name_lost_texts)(row.commit, row.page)
```

> Call sequence diagram shows 30 of 165 interactions; 135 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 34 (33 omitted); unresolved 1 of 84 (83 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/merged_surfaces.py:_sources` | 2 | - | external | 6 |
| `src/llm_wiki_cli/services/merged_surfaces.py:_sources` | 2 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/merged_surfaces.py:_read` | 13 | - | unresolved | 2 |
| `src/llm_wiki_cli/services/merged_surfaces.py:_Page.read` | 16 | - | unresolved | 5 |
| `src/llm_wiki_cli/services/merged_surfaces.py:_Page.read` | 16 | [src/llm_wiki_cli/services/described_pages.py](../modules/described_pages.md) | internal | 1 |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 20 | - | unresolved | 2 |
| `src/llm_wiki_engine/io.py:decode_markdown_bytes` | 23 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/described_pages.py:page_text` | 19 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 1 |
> Omission summary shows 8 of 54 groups; 46 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 48; effect analysis evaluated: 44, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 44 source steps with known totals: observed: 182, emitted: 182, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `name_lost_texts` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `_sources` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `json.loads` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `payload.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `row.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `row.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `row.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. name_lost_texts"]
    s2["2. _sources"]
    s3["3. json.loads"]
    s4["4. isinstance"]
    s5["5. payload.get"]
    s6["6. isinstance"]
    s7["7. isinstance"]
    s8["8. row.get"]
    s9["9. isinstance"]
    s10["10. row.get"]
    s11["11. isinstance"]
    s12["12. row.get"]
    s1 -->|"_sources(_read(...))"| s2
    s2 -. "json.loads(...)" .-> s3
    s2 -. "isinstance(payload, Mapping)" .-> s4
    s2 -. "payload.get('pages')" .-> s5
    s2 -. "isinstance(rows, list)" .-> s6
    s2 -. "isinstance(row, Mapping)" .-> s7
    s2 -. "row.get('kind')" .-> s8
    s2 -. "isinstance(row.get(...), str)" .-> s9
    s2 -. "row.get('canonical_path')" .-> s10
    s2 -. "isinstance(row.get(...), str)" .-> s11
    s2 -. "row.get('source_path')" .-> s12
    b0["filesystem_read path.read_bytes"]
    s1 -. "filesystem_read path.read_bytes" .-> b0
    b1["mutation layout.dropped.append"]
    s1 -. "mutation layout.dropped.append" .-> b1
    click s1 "../modules/merged_surfaces.md"
    click s2 "../modules/merged_surfaces.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `name_lost_texts` | `commits: WikiCommits`, `layout: Layout`, `is_preview: bool` | `SURFACE_INDEX_FILENAME`, `_SURFACES` | `layout.dropped` | - |
| `_sources` | `index: bytes \| None` | `Mapping`, `Mapping`, `PageKind` | - | `{...}`, `...` |
| `json.loads` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `payload.get` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `row.get` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `row.get` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `row.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| name_lost_texts | _sources | 236 | `_sources(_read(...))` |
| _sources | json.loads | 279 | `json.loads(...)` |
| _sources | isinstance | 282 | `isinstance(payload, Mapping)` |
| _sources | payload.get | 282 | `payload.get('pages')` |
| _sources | isinstance | 284 | `isinstance(rows, list)` |
| _sources | isinstance | 285 | `isinstance(row, Mapping)` |
| _sources | row.get | 285 | `row.get('kind')` |
| _sources | isinstance | 286 | `isinstance(row.get(...), str)` |
| _sources | row.get | 286 | `row.get('canonical_path')` |
| _sources | isinstance | 286 | `isinstance(row.get(...), str)` |
| _sources | row.get | 286 | `row.get('source_path')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| filesystem_read | `path.read_bytes` | `name_lost_texts` | 245 |
| mutation | `layout.dropped.append` | `name_lost_texts` | 247 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_sources` | `json.loads` | 279 |
| external_call | `_sources` | `isinstance` | 282 |
| unresolved_call | `_sources` | `payload.get` | 282 |
| external_call | `_sources` | `isinstance` | 284 |
| external_call | `_sources` | `isinstance` | 285 |
| unresolved_call | `_sources` | `row.get` | 285 |
| external_call | `_sources` | `isinstance` | 286 |
| unresolved_call | `_sources` | `row.get` | 286 |
| step_limit | `name_lost_texts` | `first 12 steps` | 0 |
| truncated_flow | `name_lost_texts` | `depth limit` | 0 |

## Behavior

This flow starts at `name_lost_texts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

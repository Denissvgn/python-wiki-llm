# combine_file

**Entry point:** `combine_file` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md), [wiki_media](../modules/wiki_media.md), [wiki_merge](../modules/wiki_merge.md), and 1 more

**Complete modules touched:**

- [markdown_sections](../modules/markdown_sections.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_merge](../modules/wiki_merge.md)
- [workflow_migration](../modules/workflow_migration.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as combine_file
    participant p1 as combine_log
    participant p2 as combine_index
    participant p3 as has_generated_surface_shape
    participant p4 as combine_section
    participant p5 as _is_neutral
    participant p6 as Combined
    participant p7 as _log_entries
    participant p8 as section_body
    participant p9 as has_neutral_generated_behavior
    participant p10 as exact_section_body
    participant p11 as index_custom_sections
    participant p12 as with_index_custom_sections
    participant p13 as _Choice.result
    participant p14 as preserve_level_two_section_exact
    participant p15 as _index_custom_sections
    participant p16 as _exact_section
    participant p17 as section_bounds
    participant p18 as mask_fenced_code_blocks
    participant p19 as _markdown_lines
    participant p20 as _index_sections
    participant p21 as _level_two_bounds
    participant p22 as _headings
    participant p23 as _Choice
    participant p24 as combine_log.<locals>.day
    participant p25 as _combine_parts
    participant p26 as trim_blank_lines
    participant p27 as _fence_marker
    participant p28 as _mask_line
    participant p29 as all (src/llm_wiki_cli/services…iki_merge.py:combine_file)
    participant p30 as path.partition
    p0->>p1: combine_log
    p0->>p2: combine_index
    p0->>p3: has_generated_surface_shape
    p0->>p4: combine_section
    p0->>p5: _is_neutral
    p0->>p6: Combined
    p1->>p7: _log_entries
    p3->>p8: section_body
    p5->>p9: has_neutral_generated_behavior
    p4->>p10: exact_section_body
    p2->>p11: index_custom_sections
    p2->>p12: with_index_custom_sections
    p4->>p13: _Choice.result
    p4->>p14: preserve_level_two_section_exact
    p11->>p15: _index_custom_sections
    p10->>p16: _exact_section
    p8->>p17: section_bounds
    p7->>p18: mask_fenced_code_blocks
    p15->>p19: _markdown_lines
    p15->>p20: _index_sections
    p17->>p21: _level_two_bounds
    p20->>p22: _headings
    p4->>p23: _Choice
    p1->>p24: combine_log.<locals>.day
    p2->>p25: _combine_parts
    p8->>p26: trim_blank_lines
    p18->>p27: _fence_marker
    p18->>p28: _mask_line
    p0-->>p29: all (src/llm_wiki_cli/services…iki_merge.py:combine_file)(...)
    p0-->>p30: path.partition('/')
```

> Call sequence diagram shows 30 of 172 interactions; 142 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 33 (32 omitted); unresolved 1 of 80 (79 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/merge_conflicts.py:_log_entries` | 5 | - | external | 1 |
| `src/llm_wiki_cli/services/merge_conflicts.py:_log_entries` | 5 | - | unresolved | 5 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 9 | - | unresolved | 5 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 11 | - | unresolved | 5 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 11 | - | external | 4 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 22 | - | unresolved | 2 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 22 | - | external | 3 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 9 | [src/llm_wiki_engine/wiki_media.py](../modules/wiki_media.md) | internal | 1 |
> Omission summary shows 8 of 59 groups; 51 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 60; effect analysis evaluated: 55, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 55 source steps with known totals: observed: 234, emitted: 234, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `combine_file` | `available` | `evaluated` | `available` | `14` | `14` | `0` |
| `path.partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Combined` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `combine_log` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_log_entries` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `zip (src/llm_wiki_cli/services…conflicts.py:_log_entries)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `mask_fenced_code_blocks(…).splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `mask_fenced_code_blocks` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `content.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_fence_marker` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `line.lstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. combine_file"]
    s2["2. path.partition"]
    s3["3. Combined"]
    s4["4. combine_log"]
    s5["5. _log_entries"]
    s6["6. zip (src/llm_wiki_cli/services…conflicts.py:_log_entries)"]
    s7["7. text.splitlines"]
    s8["8. mask_fenced_code_blocks(…).splitlines"]
    s9["9. mask_fenced_code_blocks"]
    s10["10. content.splitlines"]
    s11["11. _fence_marker"]
    s12["12. line.lstrip"]
    s1 -. "path.partition('/')" .-> s2
    s1 -->|"Combined(combine_log(...))"| s3
    s1 -->|"combine_log(files)"| s4
    s4 -->|"_log_entries(files.ours)"| s5
    s5 -. "zip (src/llm_wiki_cli/services…conflicts.py:_log_entries)(text.splitlines(...), ...)" .-> s6
    s5 -. "text.splitlines(data not statically known)" .-> s7
    s5 -. "mask_fenced_code_blocks(…).splitlines(…)" .-> s8
    s5 -->|"mask_fenced_code_blocks(text)"| s9
    s9 -. "content.splitlines(keepends=True)" .-> s10
    s9 -->|"_fence_marker(line)"| s11
    s11 -. "line.lstrip(data not statically known)" .-> s12
    b0["mutation entries.insert"]
    s4 -. "mutation entries.insert" .-> b0
    b1["mutation entries.append"]
    s5 -. "mutation entries.append" .-> b1
    b2["mutation masked.append"]
    s9 -. "mutation masked.append" .-> b2
    b3["mutation masked.append"]
    s9 -. "mutation masked.append" .-> b3
    b4["mutation masked.append"]
    s9 -. "mutation masked.append" .-> b4
    click s1 "../modules/wiki_merge.md"
    click s3 "../modules/merge_conflicts.md"
    click s4 "../modules/merge_conflicts.md"
    click s5 "../modules/merge_conflicts.md"
    click s9 "../modules/wiki_media.md"
    click s11 "../modules/wiki_media.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `combine_file` | `path: str`, `files: Versions`, `page: str`, `chosen: Iterable[str]`, `generated: str \| None` | `PageKind`, `PageKind`, `_NOTED_PAGES`, `_is_default_note` | - | `Combined(...)`, `combine_index(...)`, `...`, `combine_section(...)`, `None` |
| `path.partition` | - | - | - | - |
| `Combined` | - | - | - | - |
| `combine_log` | `files: Versions` | - | - | `...` |
| `_log_entries` | `text: str` | - | - | `...` |
| `zip (src/llm_wiki_cli/services…conflicts.py:_log_entries)` | - | - | - | - |
| `text.splitlines` | - | - | - | - |
| `mask_fenced_code_blocks(…).splitlines` | - | - | - | - |
| `mask_fenced_code_blocks` | `content: str` | - | - | `...` |
| `content.splitlines` | - | - | - | - |
| `_fence_marker` | `line: str` | - | - | `(...)`, `(...)`, `None` |
| `line.lstrip` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| combine_file | path.partition | 101 | `path.partition('/')` |
| combine_file | Combined | 103 | `Combined(combine_log(...))` |
| combine_file | combine_log | 103 | `combine_log(files)` |
| combine_log | _log_entries | 261 | `_log_entries(files.ours)` |
| _log_entries | zip (src/llm_wiki_cli/services…conflicts.py:_log_entries) | 251 | `zip(text.splitlines(...), ...)` |
| _log_entries | text.splitlines | 251 | `text.splitlines(data not statically known)` |
| _log_entries | mask_fenced_code_blocks(…).splitlines | 251 | `text.splitlines(data not statically known)` |
| _log_entries | mask_fenced_code_blocks | 251 | `mask_fenced_code_blocks(text)` |
| mask_fenced_code_blocks | content.splitlines | 138 | `content.splitlines(keepends=True)` |
| mask_fenced_code_blocks | _fence_marker | 139 | `_fence_marker(line)` |
| _fence_marker | line.lstrip | 255 | `line.lstrip(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `entries.insert` | `combine_log` | 274 |
| mutation | `entries.append` | `_log_entries` | 253 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 141 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 152 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 154 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `combine_file` | `path.partition` | 101 |
| external_call | `_log_entries` | `zip` | 251 |
| unresolved_call | `_log_entries` | `text.splitlines` | 251 |
| unresolved_call | `_log_entries` | `mask_fenced_code_blocks(text).splitlines` | 251 |
| unresolved_call | `mask_fenced_code_blocks` | `content.splitlines` | 138 |
| unresolved_call | `_fence_marker` | `line.lstrip` | 255 |
| step_limit | `combine_file` | `first 12 steps` | 0 |
| truncated_flow | `combine_file` | `depth limit` | 0 |

## Behavior

This flow starts at `combine_file` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

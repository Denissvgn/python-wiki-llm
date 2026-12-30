# preserve_table_description_cells

**Entry point:** `preserve_table_description_cells` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preserve_table_description_cells
    participant p1 as _markdown_lines
    participant p2 as section_bounds
    participant p3 as split_table_row
    participant p4 as is_table_separator
    participant p5 as semantic_table_key
    participant p6 as format_table_row
    participant p7 as _level_two_bounds
    participant p8 as _headings
    participant p9 as _block_lines
    participant p10 as normalize_markdown
    participant p11 as _line_content
    participant p12 as _atx_heading
    participant p13 as _first_line
    participant p14 as _scan_blocks
    participant p15 as range (src/llm_wiki_engine/markd…e_table_description_cells)
    participant p16 as headers.index
    participant p17 as len (src/llm_wiki_engine/markd…e_table_description_cells)
    participant p18 as rows.append
    participant p19 as descriptions.get
    participant p20 as (…).get (src/llm_wiki_engine/markd…e_table_description_cells)
    participant p21 as predicate
    participant p22 as '\n'.join
    participant p23 as markdown.endswith
    participant p24 as re.findall
    participant p25 as next (src/llm_wiki_engine/markd…ections.py:section_bounds)
    participant p26 as line.strip
    participant p27 as all
    participant p28 as re.sub (src/llm_wiki_engine/markd…ons.py:semantic_table_key)
    participant p29 as ' | '.join
    p0->>p1: _markdown_lines
    p0->>p2: section_bounds
    p0->>p3: split_table_row
    p0->>p4: is_table_separator
    p0->>p5: semantic_table_key
    p0->>p6: format_table_row
    p2->>p7: _level_two_bounds
    p7->>p8: _headings
    p8->>p9: _block_lines
    p1->>p10: normalize_markdown
    p1->>p11: _line_content
    p8->>p12: _atx_heading
    p9->>p13: _first_line
    p9->>p14: _scan_blocks
    p0-->>p15: range (src/llm_wiki_engine/markd…e_table_description_cells)(start, end)
    p0-->>p16: headers.index('Description')
    p0-->>p15: range (src/llm_wiki_engine/markd…e_table_description_cells)(row_start, end)
    p0-->>p17: len (src/llm_wiki_engine/markd…e_table_description_cells)(row)
    p0-->>p18: rows.append((...))
    p0-->>p19: descriptions.get(key)
    p0-->>p20: (…).get (src/llm_wiki_engine/markd…e_table_description_cells)(key)
    p0-->>p21: predicate(existing_description, row[...], old_description)
    p0-->>p22: '\n'.join(lines)
    p0-->>p23: markdown.endswith('\n')
    p1-->>p24: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p2-->>p25: next (src/llm_wiki_engine/markd…ections.py:section_bounds)(iter(...), None)
    p3-->>p26: line.strip
    p4-->>p27: all(...)
    p5-->>p28: re.sub (src/llm_wiki_engine/markd…ons.py:semantic_table_key)('\\[([^\\]]+)\\]\\([^)]+\\)', '\\1', cell)
    p6-->>p29: ' | '.join(cells)
```

> Call sequence diagram shows 30 of 111 interactions; 81 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 39 (32 omitted); unresolved 9 of 53 (44 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 4 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_line_content` | 7 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:section_bounds` | 9 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_level_two_bounds` | 12 | - | unresolved | 4 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 14 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | unresolved | 11 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | external | 17 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
> Omission summary shows 8 of 22 groups; 14 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 20; effect analysis evaluated: 20, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 20 source steps with known totals: observed: 89, emitted: 89, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. preserve_table_description_cells"]
    s2["2. _markdown_lines"]
    s3["3. re.findall"]
    s4["4. normalize_markdown"]
    s5["5. text.replace(…).replace"]
    s6["6. text.replace"]
    s7["7. _line_content"]
    s8["8. line.endswith"]
    s9["9. section_bounds"]
    s10["10. next (src/llm_wiki_engine/markd…ections.py:section_bounds)"]
    s11["11. iter"]
    s12["12. _level_two_bounds"]
    s1 -->|"_markdown_lines(markdown)"| s2
    s2 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s3
    s2 -->|"normalize_markdown(markdown)"| s4
    s4 -. "text.replace(…).replace('\r', '\n')" .-> s5
    s4 -. "text.replace('\r\n', '\n')" .-> s6
    s2 -->|"_line_content(line)"| s7
    s7 -. "line.endswith('\n')" .-> s8
    s1 -->|"section_bounds(lines, heading)"| s9
    s9 -. "next (src/llm_wiki_engine/markd…ections.py:section_bounds)(iter(...), None)" .-> s10
    s9 -. "iter(_level_two_bounds(...))" .-> s11
    s9 -->|"_level_two_bounds(lines, heading, sections)"| s12
    b0["mutation rows.append"]
    s1 -. "mutation rows.append" .-> b0
    b1["mutation found.append"]
    s12 -. "mutation found.append" .-> b1
    b2["mutation found.append"]
    s12 -. "mutation found.append" .-> b2
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s7 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s12 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preserve_table_description_cells` | `markdown: str`, `heading: str`, `descriptions: dict[str, str]`, `old_descriptions: Mapping[str, str \| tuple[str, ...]] \| None`, `should_preserve: Callable[[str \| None, str \| None, str \| tuple[str, ...] \| None], bool] \| None` | `should_preserve_semantic_value` | `row[...]`, `lines[...]` | `(...)`, `(...)`, `(...)`, `(...)` |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |
| `section_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `next(...)` |
| `next (src/llm_wiki_engine/markd…ections.py:section_bounds)` | - | - | - | - |
| `iter` | - | - | - | - |
| `_level_two_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `found` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preserve_table_description_cells | _markdown_lines | 1590 | `_markdown_lines(markdown)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| preserve_table_description_cells | section_bounds | 1591 | `section_bounds(lines, heading)` |
| section_bounds | next (src/llm_wiki_engine/markd…ections.py:section_bounds) | 1054 | `next(iter(...), None)` |
| section_bounds | iter | 1054 | `iter(_level_two_bounds(...))` |
| section_bounds | _level_two_bounds | 1054 | `_level_two_bounds(lines, heading, sections)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `rows.append` | `preserve_table_description_cells` | 1612 |
| mutation | `found.append` | `_level_two_bounds` | 1027 |
| mutation | `found.append` | `_level_two_bounds` | 1030 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| external_call | `section_bounds` | `next` | 1054 |
| external_call | `section_bounds` | `iter` | 1054 |
| step_limit | `preserve_table_description_cells` | `first 12 steps` | 0 |

## Behavior

This flow starts at `preserve_table_description_cells` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

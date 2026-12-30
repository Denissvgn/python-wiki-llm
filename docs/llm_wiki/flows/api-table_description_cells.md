# table_description_cells

**Entry point:** `table_description_cells` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as table_description_cells
    participant p1 as _markdown_lines
    participant p2 as _generated_bounds
    participant p3 as _description_table
    participant p4 as _level_two_bounds
    participant p5 as _headings
    participant p6 as _block_lines
    participant p7 as normalize_markdown
    participant p8 as _is_generated
    participant p9 as split_table_row
    participant p10 as _line_content
    participant p11 as is_table_separator
    participant p12 as semantic_table_key
    participant p13 as is_placeholder_description
    participant p14 as _atx_heading
    participant p15 as _first_line
    participant p16 as _scan_blocks
    participant p17 as isinstance
    participant p18 as copy.items
    participant p19 as (…).get (src/llm_wiki_engine/markd…y:table_description_cells)
    participant p20 as re.findall
    participant p21 as range (src/llm_wiki_engine/markd…ons.py:_description_table)
    participant p22 as headers.index
    participant p23 as len (src/llm_wiki_engine/markd…ons.py:_description_table)
    participant p24 as row[…].strip
    participant p25 as text.replace(…).replace
    participant p26 as line.endswith
    participant p27 as heading.casefold
    participant p28 as title.casefold (src/llm_wiki_engine/markd…sections.py:_is_generated)
    participant p29 as line.strip
    p0->>p1: _markdown_lines
    p0->>p2: _generated_bounds
    p0->>p3: _description_table
    p2->>p4: _level_two_bounds
    p4->>p5: _headings
    p5->>p6: _block_lines
    p1->>p7: normalize_markdown
    p2->>p8: _is_generated
    p3->>p9: split_table_row
    p1->>p10: _line_content
    p3->>p11: is_table_separator
    p3->>p12: semantic_table_key
    p3->>p13: is_placeholder_description
    p5->>p14: _atx_heading
    p6->>p15: _first_line
    p6->>p16: _scan_blocks
    p0-->>p17: isinstance(known, str)
    p0-->>p18: copy.items
    p0-->>p19: (…).get (src/llm_wiki_engine/markd…y:table_description_cells)(key, (...))
    p1-->>p20: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p3-->>p21: range (src/llm_wiki_engine/markd…ons.py:_description_table)(start, end)
    p3-->>p22: headers.index('Description')
    p3-->>p21: range (src/llm_wiki_engine/markd…ons.py:_description_table)(row_start, end)
    p3-->>p23: len (src/llm_wiki_engine/markd…ons.py:_description_table)(row)
    p3-->>p24: row[…].strip
    p7-->>p25: text.replace(…).replace('\r', '\n')
    p10-->>p26: line.endswith('\n')
    p4-->>p27: heading.casefold
    p8-->>p28: title.casefold (src/llm_wiki_engine/markd…sections.py:_is_generated)
    p9-->>p29: line.strip
```

> Call sequence diagram shows 30 of 114 interactions; 84 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 40 (35 omitted); unresolved 9 of 54 (45 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 4 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 12 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 14 | - | unresolved | 11 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 14 | - | external | 17 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 14 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 17 | - | unresolved | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 17 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 29 | - | unresolved | 1 |
> Omission summary shows 8 of 24 groups; 16 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 21; effect analysis evaluated: 21, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 21 source steps with known totals: observed: 92, emitted: 92, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. table_description_cells"]
    s2["2. _markdown_lines"]
    s3["3. re.findall"]
    s4["4. normalize_markdown"]
    s5["5. text.replace(…).replace"]
    s6["6. text.replace"]
    s7["7. _line_content"]
    s8["8. line.endswith"]
    s9["9. _generated_bounds"]
    s10["10. _level_two_bounds"]
    s11["11. heading.casefold"]
    s12["12. _headings"]
    s1 -->|"_markdown_lines(markdown)"| s2
    s2 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s3
    s2 -->|"normalize_markdown(markdown)"| s4
    s4 -. "text.replace(…).replace('\r', '\n')" .-> s5
    s4 -. "text.replace('\r\n', '\n')" .-> s6
    s2 -->|"_line_content(line)"| s7
    s7 -. "line.endswith('\n')" .-> s8
    s1 -->|"_generated_bounds(lines, heading)"| s9
    s9 -->|"_level_two_bounds(lines, heading)"| s10
    s10 -. "heading.casefold(data not statically known)" .-> s11
    s10 -->|"_headings(lines, lacking=...)"| s12
    b0["mutation found.append"]
    s10 -. "mutation found.append" .-> b0
    b1["mutation found.append"]
    s10 -. "mutation found.append" .-> b1
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s7 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s10 "../modules/markdown_sections.md"
    click s12 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `table_description_cells` | `markdown: str`, `heading: str`, `old_descriptions: Mapping[str, str \| tuple[str, ...]] \| None` | - | `descriptions[...]` | `{...}`, `descriptions` |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |
| `_generated_bounds` | `lines: list[str]`, `heading: str` | - | - | `...` |
| `_level_two_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `found` |
| `heading.casefold` | - | - | - | - |
| `_headings` | `lines: list[str]`, `is_section: Callable[[str, list[str]], bool] \| None`, `lacking: Mapping[tuple[int, str], Collection[str]] \| None` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| table_description_cells | _markdown_lines | 1557 | `_markdown_lines(markdown)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| table_description_cells | _generated_bounds | 1560 | `_generated_bounds(lines, heading)` |
| _generated_bounds | _level_two_bounds | 1040 | `_level_two_bounds(lines, heading)` |
| _level_two_bounds | heading.casefold | 1018 | `heading.casefold(data not statically known)` |
| _level_two_bounds | _headings | 1021 | `_headings(lines, lacking=...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `found.append` | `_level_two_bounds` | 1027 |
| mutation | `found.append` | `_level_two_bounds` | 1030 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| unresolved_call | `_level_two_bounds` | `heading.casefold` | 1018 |
| step_limit | `table_description_cells` | `first 12 steps` | 0 |

## Behavior

This flow starts at `table_description_cells` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

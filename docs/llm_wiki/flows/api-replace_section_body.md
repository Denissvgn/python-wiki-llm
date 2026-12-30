# replace_section_body

**Entry point:** `replace_section_body` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as replace_section_body
    participant p1 as _markdown_lines
    participant p2 as section_bounds
    participant p3 as _replace_lines
    participant p4 as _level_two_bounds
    participant p5 as _headings
    participant p6 as _block_lines
    participant p7 as normalize_markdown
    participant p8 as _line_content
    participant p9 as _atx_heading
    participant p10 as _first_line
    participant p11 as _scan_blocks
    participant p12 as re.findall
    participant p13 as '\n'.join
    participant p14 as next (src/llm_wiki_engine/markd…sections.py:section_bounds)
    participant p15 as iter
    participant p16 as text.replace(…).replace
    participant p17 as line.endswith
    participant p18 as heading.casefold
    participant p19 as text.replace
    participant p20 as found.append
    participant p21 as title.casefold
    participant p22 as len (src/llm_wiki_engine/markd…tions.py:_level_two_bounds)
    participant p23 as line.rstrip
    participant p24 as enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)
    participant p25 as heading[…].casefold
    participant p26 as enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p27 as len (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p28 as zip
    participant p29 as is_section
    p0->>p1: _markdown_lines
    p0->>p2: section_bounds
    p0->>p3: _replace_lines
    p2->>p4: _level_two_bounds
    p4->>p5: _headings
    p5->>p6: _block_lines
    p1->>p7: normalize_markdown
    p1->>p8: _line_content
    p5->>p9: _atx_heading
    p6->>p10: _first_line
    p6->>p11: _scan_blocks
    p1-->>p12: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p3-->>p13: '\n'.join([...])
    p2-->>p14: next (src/llm_wiki_engine/markd…sections.py:section_bounds)(iter(...), None)
    p2-->>p15: iter(_level_two_bounds(...))
    p7-->>p16: text.replace(…).replace('\r', '\n')
    p8-->>p17: line.endswith('\n')
    p4-->>p18: heading.casefold
    p7-->>p19: text.replace('\r\n', '\n')
    p4-->>p20: found.append((...))
    p4-->>p21: title.casefold
    p4-->>p20: found.append((...))
    p4-->>p22: len (src/llm_wiki_engine/markd…tions.py:_level_two_bounds)(lines)
    p5-->>p23: line.rstrip('\r\n')
    p5-->>p24: enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)(plain)
    p6-->>p25: heading[…].casefold
    p6-->>p26: enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p6-->>p27: len (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p6-->>p28: zip(titles, ends)
    p6-->>p29: is_section(title, ...)
```

> Call sequence diagram shows 30 of 73 interactions; 43 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 8 of 30 (22 omitted); unresolved 11 of 29 (18 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 19 | - | unresolved | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 19 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | unresolved | 9 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 31 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 31 | - | external | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 36 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 36 | - | unresolved | 5 |
> Omission summary shows 8 of 10 groups; 2 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 15, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 54, emitted: 54, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. replace_section_body"]
    s2["2. _markdown_lines"]
    s3["3. re.findall"]
    s4["4. normalize_markdown"]
    s5["5. text.replace(…).replace"]
    s6["6. text.replace"]
    s7["7. _line_content"]
    s8["8. line.endswith"]
    s9["9. section_bounds"]
    s10["10. next (src/llm_wiki_engine/markd…sections.py:section_bounds)"]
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
    s9 -. "next (src/llm_wiki_engine/markd…sections.py:section_bounds)(iter(...), None)" .-> s10
    s9 -. "iter(_level_two_bounds(...))" .-> s11
    s9 -->|"_level_two_bounds(lines, heading, sections)"| s12
    b0["mutation found.append"]
    s12 -. "mutation found.append" .-> b0
    b1["mutation found.append"]
    s12 -. "mutation found.append" .-> b1
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s7 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s12 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `replace_section_body` | `markdown: str`, `heading: str`, `body: str` | - | - | `...` |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |
| `section_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `next(...)` |
| `next (src/llm_wiki_engine/markd…sections.py:section_bounds)` | - | - | - | - |
| `iter` | - | - | - | - |
| `_level_two_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `found` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| replace_section_body | _markdown_lines | 1320 | `_markdown_lines(markdown)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| replace_section_body | section_bounds | 1321 | `section_bounds(lines, heading)` |
| section_bounds | next (src/llm_wiki_engine/markd…sections.py:section_bounds) | 1054 | `next(iter(...), None)` |
| section_bounds | iter | 1054 | `iter(_level_two_bounds(...))` |
| section_bounds | _level_two_bounds | 1054 | `_level_two_bounds(lines, heading, sections)` |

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
| external_call | `section_bounds` | `next` | 1054 |
| external_call | `section_bounds` | `iter` | 1054 |
| step_limit | `replace_section_body` | `first 12 steps` | 0 |

## Behavior

This flow starts at `replace_section_body` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

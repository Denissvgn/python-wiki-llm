# section_body

**Entry point:** `section_body` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as section_body
    participant p1 as _markdown_lines
    participant p2 as section_bounds
    participant p3 as trim_blank_lines
    participant p4 as _level_two_bounds
    participant p5 as _headings
    participant p6 as _block_lines
    participant p7 as normalize_markdown
    participant p8 as _line_content
    participant p9 as _atx_heading
    participant p10 as _first_line
    participant p11 as _scan_blocks
    participant p12 as re.findall
    participant p13 as (…).join(…).strip
    participant p14 as '\n'.join
    participant p15 as next (src/llm_wiki_engine/markd…sections.py:section_bounds)
    participant p16 as len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    participant p17 as iter
    participant p18 as lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    participant p19 as lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    participant p20 as text.replace(…).replace
    participant p21 as line.endswith
    participant p22 as heading.casefold
    participant p23 as text.replace
    participant p24 as found.append
    participant p25 as title.casefold
    participant p26 as len (src/llm_wiki_engine/markd…tions.py:_level_two_bounds)
    participant p27 as line.rstrip
    participant p28 as enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)
    participant p29 as heading[…].casefold
    p0->>p1: _markdown_lines
    p0->>p2: section_bounds
    p0->>p3: trim_blank_lines
    p2->>p4: _level_two_bounds
    p4->>p5: _headings
    p5->>p6: _block_lines
    p1->>p7: normalize_markdown
    p1->>p8: _line_content
    p5->>p9: _atx_heading
    p6->>p10: _first_line
    p6->>p11: _scan_blocks
    p1-->>p12: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p0-->>p13: (…).join(…).strip
    p0-->>p14: '\n'.join(trim_blank_lines(...))
    p2-->>p15: next (src/llm_wiki_engine/markd…sections.py:section_bounds)(iter(...), None)
    p3-->>p16: len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)(lines)
    p2-->>p17: iter(_level_two_bounds(...))
    p3-->>p18: lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    p3-->>p19: lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    p7-->>p20: text.replace(…).replace('\r', '\n')
    p8-->>p21: line.endswith('\n')
    p4-->>p22: heading.casefold
    p7-->>p23: text.replace('\r\n', '\n')
    p4-->>p24: found.append((...))
    p4-->>p25: title.casefold
    p4-->>p24: found.append((...))
    p4-->>p26: len (src/llm_wiki_engine/markd…tions.py:_level_two_bounds)(lines)
    p5-->>p27: line.rstrip('\r\n')
    p5-->>p28: enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)(plain)
    p6-->>p29: heading[…].casefold
```

> Call sequence diagram shows 30 of 76 interactions; 46 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 31 (25 omitted); unresolved 13 of 32 (19 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | external | 17 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 19 | - | unresolved | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 19 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | unresolved | 10 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 31 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 31 | - | external | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 36 | - | external | 3 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 14; effect analysis evaluated: 14, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 14 source steps with known totals: observed: 50, emitted: 50, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. section_body"]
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
    s1 -->|"section_bounds(lines, heading, sections)"| s9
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
| `section_body` | `markdown: str`, `heading: str`, `sections: Collection[str]` | - | - | `None`, `...` |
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
| section_body | _markdown_lines | 1300 | `_markdown_lines(markdown)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| section_body | section_bounds | 1301 | `section_bounds(lines, heading, sections)` |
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
| step_limit | `section_body` | `first 12 steps` | 0 |

## Behavior

This flow starts at `section_body` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

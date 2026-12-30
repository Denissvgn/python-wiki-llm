# uncover_sections

**Entry point:** `uncover_sections` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as uncover_sections
    participant p1 as _markdown_lines
    participant p2 as _headings
    participant p3 as close_open_block
    participant p4 as _block_lines
    participant p5 as _scan_blocks
    participant p6 as normalize_markdown
    participant p7 as _line_content
    participant p8 as _atx_heading
    participant p9 as _first_line
    participant p10 as zip (src/llm_wiki_engine/markd…ctions.py:uncover_sections)
    participant p11 as ''.join
    participant p12 as len (src/llm_wiki_engine/markd…ctions.py:uncover_sections)
    participant p13 as re.findall
    participant p14 as line.rstrip
    participant p15 as enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)
    participant p16 as text.rstrip
    participant p17 as text.replace(…).replace
    participant p18 as line.endswith
    participant p19 as heading[…].casefold
    participant p20 as text.replace
    participant p21 as enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p22 as len (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p23 as zip (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p24 as is_section
    participant p25 as marks.append
    participant p26 as (…).get
    participant p27 as any
    participant p28 as range
    p0->>p1: _markdown_lines
    p0->>p2: _headings
    p0->>p3: close_open_block
    p2->>p4: _block_lines
    p3->>p5: _scan_blocks
    p1->>p6: normalize_markdown
    p1->>p7: _line_content
    p2->>p8: _atx_heading
    p4->>p9: _first_line
    p0-->>p10: zip (src/llm_wiki_engine/markd…ctions.py:uncover_sections)([...], [...])
    p0-->>p11: ''.join(...)
    p0-->>p12: len (src/llm_wiki_engine/markd…ctions.py:uncover_sections)(lines)
    p0-->>p11: ''.join([...])
    p1-->>p13: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p2-->>p14: line.rstrip('\r\n')
    p2-->>p15: enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)(plain)
    p3-->>p16: text.rstrip('\n')
    p6-->>p17: text.replace(…).replace('\r', '\n')
    p7-->>p18: line.endswith('\n')
    p4-->>p19: heading[…].casefold
    p6-->>p20: text.replace('\r\n', '\n')
    p4-->>p21: enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p4-->>p22: len (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p4-->>p23: zip (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(titles, ends)
    p4-->>p24: is_section(title, ...)
    p4-->>p25: marks.append((...))
    p4-->>p26: (…).get((...))
    p4-->>p25: marks.append((...))
    p4-->>p27: any(...)
    p4-->>p28: range(start, ...)
```

> Call sequence diagram shows 30 of 70 interactions; 40 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 9 of 29 (20 omitted); unresolved 12 of 27 (15 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 11 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 14 | - | unresolved | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 14 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 26 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 26 | - | external | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 31 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 31 | - | unresolved | 5 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 11 | - | unresolved | 6 |
> Omission summary shows 8 of 11 groups; 3 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 15, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 46, emitted: 46, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. uncover_sections"]
    s2["2. _markdown_lines"]
    s3["3. re.findall"]
    s4["4. normalize_markdown"]
    s5["5. text.replace(…).replace"]
    s6["6. text.replace"]
    s7["7. _line_content"]
    s8["8. line.endswith"]
    s9["9. _headings"]
    s10["10. line.rstrip"]
    s11["11. _block_lines"]
    s12["12. heading[…].casefold"]
    s1 -->|"_markdown_lines(markdown)"| s2
    s2 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s3
    s2 -->|"normalize_markdown(markdown)"| s4
    s4 -. "text.replace(…).replace('\r', '\n')" .-> s5
    s4 -. "text.replace('\r\n', '\n')" .-> s6
    s2 -->|"_line_content(line)"| s7
    s7 -. "line.endswith('\n')" .-> s8
    s1 -->|"_headings(lines, is_section)"| s9
    s9 -. "line.rstrip('\r\n')" .-> s10
    s9 -->|"_block_lines(plain, is_section, lacking)"| s11
    s11 -. "heading[…].casefold(data not statically known)" .-> s12
    b0["mutation marks.append"]
    s11 -. "mutation marks.append" .-> b0
    b1["mutation marks.append"]
    s11 -. "mutation marks.append" .-> b1
    b2["mutation hidden.update"]
    s11 -. "mutation hidden.update" .-> b2
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s7 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `uncover_sections` | `markdown: str`, `starts: Mapping[str, str]` | - | - | `...` |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |
| `_headings` | `lines: list[str]`, `is_section: Callable[[str, list[str]], bool] \| None`, `lacking: Mapping[tuple[int, str], Collection[str]] \| None` | - | - | `...` |
| `line.rstrip` | - | - | - | - |
| `_block_lines` | `lines: list[str]`, `is_section: Callable[[str, list[str]], bool] \| None`, `lacking: Mapping[tuple[int, str], Collection[str]] \| None` | - | `closing[...]` | `hidden` |
| `heading[…].casefold` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| uncover_sections | _markdown_lines | 979 | `_markdown_lines(markdown)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| uncover_sections | _headings | 980 | `_headings(lines, is_section)` |
| _headings | line.rstrip | 1002 | `line.rstrip('\r\n')` |
| _headings | _block_lines | 1003 | `_block_lines(plain, is_section, lacking)` |
| _block_lines | heading[…].casefold | 867 | `heading[1].casefold(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `marks.append` | `_block_lines` | 881 |
| mutation | `marks.append` | `_block_lines` | 884 |
| mutation | `hidden.update` | `_block_lines` | 926 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| unresolved_call | `_headings` | `line.rstrip` | 1002 |
| unresolved_call | `_block_lines` | `heading[1].casefold` | 867 |
| step_limit | `uncover_sections` | `first 12 steps` | 0 |

## Behavior

This flow starts at `uncover_sections` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

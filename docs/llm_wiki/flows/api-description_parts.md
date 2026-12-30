# description_parts

**Entry point:** `description_parts` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as description_parts
    participant p1 as _markdown_lines
    participant p2 as _part_texts
    participant p3 as _headings
    participant p4 as _part_names
    participant p5 as close_open_block
    participant p6 as _block_lines
    participant p7 as normalize_markdown
    participant p8 as _line_content
    participant p9 as trim_blank_lines
    participant p10 as _atx_heading
    participant p11 as _scan_blocks
    participant p12 as _first_line
    participant p13 as re.findall
    participant p14 as names.items
    participant p15 as Counter
    participant p16 as line.rstrip
    participant p17 as title.casefold
    participant p18 as '\n'.join
    participant p19 as enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)
    participant p20 as zip (src/llm_wiki_engine/markdown_sections.py:_part_texts)
    participant p21 as len (src/llm_wiki_engine/markdown_sections.py:_part_texts)
    participant p22 as text.replace(…).replace
    participant p23 as line.endswith
    participant p24 as len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    participant p25 as heading[…].casefold
    participant p26 as text.replace
    participant p27 as lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    participant p28 as enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p29 as text.rstrip
    participant p30 as lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    p0->>p1: _markdown_lines
    p0->>p2: _part_texts
    p0->>p3: _headings
    p0->>p4: _part_names
    p2->>p5: close_open_block
    p3->>p6: _block_lines
    p1->>p7: normalize_markdown
    p1->>p8: _line_content
    p2->>p9: trim_blank_lines
    p3->>p10: _atx_heading
    p5->>p11: _scan_blocks
    p6->>p12: _first_line
    p1-->>p13: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p2-->>p14: names.items
    p4-->>p15: Counter
    p3-->>p16: line.rstrip('\r\n')
    p4-->>p17: title.casefold
    p2-->>p18: '\n'.join(trim_blank_lines(...))
    p3-->>p19: enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)(plain)
    p2-->>p20: zip (src/llm_wiki_engine/markdown_sections.py:_part_texts)(starts, [...])
    p2-->>p21: len (src/llm_wiki_engine/markdown_sections.py:_part_texts)(lines)
    p7-->>p22: text.replace(…).replace('\r', '\n')
    p8-->>p23: line.endswith('\n')
    p9-->>p24: len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)(lines)
    p6-->>p25: heading[…].casefold
    p7-->>p26: text.replace('\r\n', '\n')
    p9-->>p27: lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    p6-->>p28: enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p5-->>p29: text.rstrip('\n')
    p9-->>p30: lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
```

> Call sequence diagram shows 30 of 77 interactions; 47 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 31 (24 omitted); unresolved 11 of 30 (19 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 12 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 12 | - | unresolved | 5 |
| `src/llm_wiki_engine/markdown_sections.py:close_open_block` | 11 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 35 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 38 | - | unresolved | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 38 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 35 | - | external | 16 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 35 | - | unresolved | 10 |
> Omission summary shows 8 of 10 groups; 2 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 17; effect analysis evaluated: 17, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 17 source steps with known totals: observed: 52, emitted: 52, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. description_parts"]
    s2["2. _markdown_lines"]
    s3["3. re.findall"]
    s4["4. normalize_markdown"]
    s5["5. text.replace(…).replace"]
    s6["6. text.replace"]
    s7["7. _line_content"]
    s8["8. line.endswith"]
    s9["9. _part_texts"]
    s10["10. names.items"]
    s11["11. close_open_block"]
    s12["12. _scan_blocks"]
    s1 -->|"_markdown_lines(text)"| s2
    s2 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s3
    s2 -->|"normalize_markdown(markdown)"| s4
    s4 -. "text.replace(…).replace('\r', '\n')" .-> s5
    s4 -. "text.replace('\r\n', '\n')" .-> s6
    s2 -->|"_line_content(line)"| s7
    s7 -. "line.endswith('\n')" .-> s8
    s1 -->|"_part_texts(lines, _part_names(...))"| s9
    s9 -. "names.items(data not statically known)" .-> s10
    s9 -->|"close_open_block(...)"| s11
    s11 -->|"_scan_blocks(_markdown_lines(...))"| s12
    b0["mutation comments.append"]
    s12 -. "mutation comments.append" .-> b0
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s7 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
    click s12 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `description_parts` | `text: str` | - | - | `_part_texts(...)` |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |
| `_part_texts` | `lines: list[str]`, `names: Mapping[int, tuple[int, str, int]]` | - | - | `...` |
| `names.items` | - | - | - | - |
| `close_open_block` | `text: str` | - | - | `...` |
| `_scan_blocks` | `lines: Iterable[str]` | - | - | `(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| description_parts | _markdown_lines | 1131 | `_markdown_lines(text)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| description_parts | _part_texts | 1132 | `_part_texts(lines, _part_names(...))` |
| _part_texts | names.items | 1116 | `names.items(data not statically known)` |
| _part_texts | close_open_block | 1118 | `close_open_block(...)` |
| close_open_block | _scan_blocks | 966 | `_scan_blocks(_markdown_lines(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `comments.append` | `_scan_blocks` | 943 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| unresolved_call | `_part_texts` | `names.items` | 1116 |
| step_limit | `description_parts` | `first 12 steps` | 0 |

## Behavior

This flow starts at `description_parts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

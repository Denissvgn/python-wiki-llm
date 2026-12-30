# replace_generated_body

**Entry point:** `replace_generated_body` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as replace_generated_body
    participant p1 as _markdown_lines
    participant p2 as _generated_bounds
    participant p3 as _replace_lines
    participant p4 as trim_blank_lines
    participant p5 as _level_two_bounds
    participant p6 as _headings
    participant p7 as _block_lines
    participant p8 as normalize_markdown
    participant p9 as _is_generated
    participant p10 as _line_content
    participant p11 as _atx_heading
    participant p12 as _first_line
    participant p13 as _scan_blocks
    participant p14 as min
    participant p15 as (…).join(…).strip
    participant p16 as len (src/llm_wiki_engine/markd….py:replace_generated_body)
    participant p17 as '\n'.join (src/llm_wiki_engine/markd….py:replace_generated_body)
    participant p18 as re.findall
    participant p19 as '\n'.join (src/llm_wiki_engine/markd…sections.py:_replace_lines)
    participant p20 as len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    participant p21 as lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    participant p22 as lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    participant p23 as text.replace(…).replace
    participant p24 as line.endswith
    participant p25 as heading.casefold
    participant p26 as title.casefold (src/llm_wiki_engine/markd…_sections.py:_is_generated)
    participant p27 as text.replace
    participant p28 as _GENERATED_STARTS.get
    participant p29 as found.append
    p0->>p1: _markdown_lines
    p0->>p2: _generated_bounds
    p0->>p3: _replace_lines
    p0->>p4: trim_blank_lines
    p2->>p5: _level_two_bounds
    p5->>p6: _headings
    p6->>p7: _block_lines
    p1->>p8: normalize_markdown
    p2->>p9: _is_generated
    p1->>p10: _line_content
    p6->>p11: _atx_heading
    p7->>p12: _first_line
    p7->>p13: _scan_blocks
    p0-->>p14: min(len(...), len(...))
    p0-->>p15: (…).join(…).strip
    p0-->>p16: len (src/llm_wiki_engine/markd….py:replace_generated_body)(targets)
    p0-->>p16: len (src/llm_wiki_engine/markd….py:replace_generated_body)(sources)
    p0-->>p17: '\n'.join (src/llm_wiki_engine/markd….py:replace_generated_body)(trim_blank_lines(...))
    p1-->>p18: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p3-->>p19: '\n'.join (src/llm_wiki_engine/markd…sections.py:_replace_lines)([...])
    p4-->>p20: len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)(lines)
    p4-->>p21: lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    p4-->>p22: lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    p8-->>p23: text.replace(…).replace('\r', '\n')
    p10-->>p24: line.endswith('\n')
    p5-->>p25: heading.casefold
    p9-->>p26: title.casefold (src/llm_wiki_engine/markd…_sections.py:_is_generated)
    p8-->>p27: text.replace('\r\n', '\n')
    p9-->>p28: _GENERATED_STARTS.get(title, (...))
    p5-->>p29: found.append((...))
```

> Call sequence diagram shows 30 of 88 interactions; 58 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 34 (29 omitted); unresolved 12 of 36 (24 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:replace_generated_body` | 1 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 13 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 15 | - | unresolved | 11 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 15 | - | external | 17 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 15 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 18 | - | unresolved | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 18 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 30 | - | unresolved | 1 |
> Omission summary shows 8 of 17 groups; 9 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 19; effect analysis evaluated: 19, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 19 source steps with known totals: observed: 67, emitted: 67, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. replace_generated_body"]
    s2["2. _markdown_lines"]
    s3["3. re.findall"]
    s4["4. normalize_markdown"]
    s5["5. text.replace(…).replace"]
    s6["6. text.replace"]
    s7["7. _line_content"]
    s8["8. line.endswith"]
    s9["9. _markdown_lines"]
    s10["10. _generated_bounds"]
    s11["11. _level_two_bounds"]
    s12["12. heading.casefold"]
    s1 -->|"_markdown_lines(existing)"| s2
    s2 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s3
    s2 -->|"normalize_markdown(markdown)"| s4
    s4 -. "text.replace(…).replace('\r', '\n')" .-> s5
    s4 -. "text.replace('\r\n', '\n')" .-> s6
    s2 -->|"_line_content(line)"| s7
    s7 -. "line.endswith('\n')" .-> s8
    s1 -->|"_markdown_lines(generated)"| s9
    s1 -->|"_generated_bounds(old, heading)"| s10
    s10 -->|"_level_two_bounds(lines, heading)"| s11
    s11 -. "heading.casefold(data not statically known)" .-> s12
    b0["mutation found.append"]
    s11 -. "mutation found.append" .-> b0
    b1["mutation found.append"]
    s11 -. "mutation found.append" .-> b1
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s7 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s10 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `replace_generated_body` | `existing: str`, `generated: str`, `heading: str` | - | - | `existing`, `_replace_lines(...)` |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `_generated_bounds` | `lines: list[str]`, `heading: str` | - | - | `...` |
| `_level_two_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `found` |
| `heading.casefold` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| replace_generated_body | _markdown_lines | 1332 | `_markdown_lines(existing)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| replace_generated_body | _markdown_lines | 1332 | `_markdown_lines(generated)` |
| replace_generated_body | _generated_bounds | 1333 | `_generated_bounds(old, heading)` |
| _generated_bounds | _level_two_bounds | 1040 | `_level_two_bounds(lines, heading)` |
| _level_two_bounds | heading.casefold | 1018 | `heading.casefold(data not statically known)` |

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
| step_limit | `replace_generated_body` | `first 12 steps` | 0 |

## Behavior

This flow starts at `replace_generated_body` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

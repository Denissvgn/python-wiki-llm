# replace_generated_section

**Entry point:** `replace_generated_section` (`api`)
**Source:** [section_ownership](../modules/section_ownership.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as replace_generated_section
    participant p1 as replace_generated_body
    participant p2 as _markdown_lines
    participant p3 as _generated_bounds
    participant p4 as _replace_lines
    participant p5 as _level_two_bounds
    participant p6 as _headings
    participant p7 as _block_lines
    participant p8 as trim_blank_lines
    participant p9 as normalize_markdown
    participant p10 as _is_generated
    participant p11 as _line_content
    participant p12 as _atx_heading
    participant p13 as _first_line
    participant p14 as _scan_blocks
    participant p15 as min
    participant p16 as existing.endswith
    participant p17 as updated.endswith
    participant p18 as len (src/llm_wiki_engine/markd….py:replace_generated_body)
    participant p19 as (…).join(…).strip
    participant p20 as '\n'.join (src/llm_wiki_engine/markd….py:replace_generated_body)
    participant p21 as re.findall
    participant p22 as '\n'.join (src/llm_wiki_engine/markd…sections.py:_replace_lines)
    participant p23 as len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    participant p24 as lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    participant p25 as lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    participant p26 as text.replace(…).replace
    participant p27 as line.endswith
    participant p28 as heading.casefold
    participant p29 as title.casefold (src/llm_wiki_engine/markd…_sections.py:_is_generated)
    p0->>p1: replace_generated_body
    p1->>p2: _markdown_lines
    p1->>p3: _generated_bounds
    p1->>p4: _replace_lines
    p3->>p5: _level_two_bounds
    p5->>p6: _headings
    p6->>p7: _block_lines
    p1->>p8: trim_blank_lines
    p2->>p9: normalize_markdown
    p3->>p10: _is_generated
    p2->>p11: _line_content
    p6->>p12: _atx_heading
    p7->>p13: _first_line
    p7->>p14: _scan_blocks
    p1-->>p15: min(len(...), len(...))
    p0-->>p16: existing.endswith('\n')
    p0-->>p17: updated.endswith('\n')
    p1-->>p18: len (src/llm_wiki_engine/markd….py:replace_generated_body)(targets)
    p1-->>p18: len (src/llm_wiki_engine/markd….py:replace_generated_body)(sources)
    p1-->>p19: (…).join(…).strip
    p1-->>p20: '\n'.join (src/llm_wiki_engine/markd….py:replace_generated_body)(trim_blank_lines(...))
    p2-->>p21: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p4-->>p22: '\n'.join (src/llm_wiki_engine/markd…sections.py:_replace_lines)([...])
    p8-->>p23: len (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)(lines)
    p8-->>p24: lines[…].strip (src/llm_wiki_engine/markd…ons.py:trim_blank_lines, 1)
    p8-->>p25: lines[…].strip (src/llm_wiki_engine/markd…ctions.py:trim_blank_lines)
    p9-->>p26: text.replace(…).replace('\r', '\n')
    p11-->>p27: line.endswith('\n')
    p5-->>p28: heading.casefold
    p10-->>p29: title.casefold (src/llm_wiki_engine/markd…_sections.py:_is_generated)
```

> Call sequence diagram shows 30 of 74 interactions; 44 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 26 (21 omitted); unresolved 11 of 29 (18 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 5 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:replace_generated_body` | 2 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 14 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | unresolved | 11 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | external | 17 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 14 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_level_two_bounds` | 12 | - | unresolved | 3 |
> Omission summary shows 8 of 12 groups; 4 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 20; effect analysis evaluated: 20, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 20 source steps with known totals: observed: 71, emitted: 71, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. replace_generated_section"]
    s2["2. replace_generated_body"]
    s3["3. _markdown_lines"]
    s4["4. re.findall"]
    s5["5. normalize_markdown"]
    s6["6. text.replace(…).replace"]
    s7["7. text.replace"]
    s8["8. _line_content"]
    s9["9. line.endswith"]
    s10["10. _markdown_lines"]
    s11["11. _generated_bounds"]
    s12["12. _level_two_bounds"]
    s1 -->|"replace_generated_body(existing, generated, heading)"| s2
    s2 -->|"_markdown_lines(existing)"| s3
    s3 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s4
    s3 -->|"normalize_markdown(markdown)"| s5
    s5 -. "text.replace(…).replace('\r', '\n')" .-> s6
    s5 -. "text.replace('\r\n', '\n')" .-> s7
    s3 -->|"_line_content(line)"| s8
    s8 -. "line.endswith('\n')" .-> s9
    s2 -->|"_markdown_lines(generated)"| s10
    s2 -->|"_generated_bounds(old, heading)"| s11
    s11 -->|"_level_two_bounds(lines, heading)"| s12
    b0["mutation found.append"]
    s12 -. "mutation found.append" .-> b0
    b1["mutation found.append"]
    s12 -. "mutation found.append" .-> b1
    click s1 "../modules/section_ownership.md"
    click s2 "../modules/markdown_sections.md"
    click s3 "../modules/markdown_sections.md"
    click s5 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s10 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
    click s12 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `replace_generated_section` | `existing: str`, `generated: str`, `heading: str` | - | - | `updated` |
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

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| replace_generated_section | replace_generated_body | 1387 | `replace_generated_body(existing, generated, heading)` |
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
| step_limit | `replace_generated_section` | `first 12 steps` | 0 |
| truncated_flow | `replace_generated_section` | `depth limit` | 0 |

## Behavior

This flow starts at `replace_generated_section` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

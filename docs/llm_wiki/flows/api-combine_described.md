# combine_described

**Entry point:** `combine_described` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md), [section_ownership](../modules/section_ownership.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as combine_described
    participant p1 as describe_page
    participant p2 as _with_cells
    participant p3 as section_body
    participant p4 as replace_generated_section
    participant p5 as _Choice.result
    participant p6 as _Page
    participant p7 as _Choice
    participant p8 as description_parts
    participant p9 as _combine_parts
    participant p10 as replace_generated_body
    participant p11 as _markdown_lines
    participant p12 as section_bounds
    participant p13 as _headings
    participant p14 as _shown_docstring
    participant p15 as _describe
    participant p16 as _block_lines
    participant p17 as _part_texts
    participant p18 as _level_two_bounds
    participant p19 as _generated_bounds
    participant p20 as _replace_lines
    participant p21 as close_open_block
    participant p22 as normalize_markdown
    participant p23 as Combined
    participant p24 as _description_line
    participant p25 as split_table_row
    participant p26 as trim_blank_lines
    participant p27 as is_table_separator
    participant p28 as semantic_table_key
    participant p29 as any (src/llm_wiki_cli/services…icts.py:combine_described)
    participant p30 as new.following_sections
    p0->>p1: describe_page
    p0->>p2: _with_cells
    p0->>p3: section_body
    p0->>p4: replace_generated_section
    p0->>p5: _Choice.result
    p0->>p6: _Page
    p0->>p7: _Choice
    p0->>p8: description_parts
    p0->>p9: _combine_parts
    p4->>p10: replace_generated_body
    p1->>p11: _markdown_lines
    p2->>p12: section_bounds
    p1->>p13: _headings
    p1->>p14: _shown_docstring
    p1->>p15: _describe
    p13->>p16: _block_lines
    p8->>p17: _part_texts
    p12->>p18: _level_two_bounds
    p10->>p19: _generated_bounds
    p10->>p20: _replace_lines
    p17->>p21: close_open_block
    p1->>p22: normalize_markdown
    p5->>p23: Combined
    p1->>p24: _description_line
    p2->>p25: split_table_row
    p3->>p26: trim_blank_lines
    p2->>p27: is_table_separator
    p2->>p28: semantic_table_key
    p0-->>p29: any (src/llm_wiki_cli/services…icts.py:combine_described)(parts.values(...))
    p0-->>p30: new.following_sections
```

> Call sequence diagram shows 30 of 251 interactions; 221 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 68 (67 omitted); unresolved 1 of 115 (114 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 3 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 6 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 6 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_line_content` | 9 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_description_line` | 11 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_description_line` | 11 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 14 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 16 | - | unresolved | 11 |
> Omission summary shows 8 of 68 groups; 60 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 69; effect analysis evaluated: 64, partial: 3, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 67 source steps with known totals: observed: 303, emitted: 294, omitted: 9. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `combine_described` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `describe_page` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `normalize_markdown` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `text.replace(…).replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_markdown_lines` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `re.findall` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `normalize_markdown` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_line_content` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `line.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_description_line` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `next (src/llm_wiki_engine/markd…ions.py:_description_line)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. combine_described"]
    s2["2. describe_page"]
    s3["3. normalize_markdown"]
    s4["4. text.replace(…).replace"]
    s5["5. text.replace"]
    s6["6. _markdown_lines"]
    s7["7. re.findall"]
    s8["8. normalize_markdown"]
    s9["9. _line_content"]
    s10["10. line.endswith"]
    s11["11. _description_line"]
    s12["12. next (src/llm_wiki_engine/markd…ions.py:_description_line)"]
    s1 -->|"describe_page(generated)"| s2
    s2 -->|"normalize_markdown(markdown)"| s3
    s3 -. "text.replace(…).replace('\r', '\n')" .-> s4
    s3 -. "text.replace('\r\n', '\n')" .-> s5
    s2 -->|"_markdown_lines(text)"| s6
    s6 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s7
    s6 -->|"normalize_markdown(markdown)"| s8
    s6 -->|"_line_content(line)"| s9
    s9 -. "line.endswith('\n')" .-> s10
    s2 -->|"_description_line(_headings(...))"| s11
    s11 -. "next (src/llm_wiki_engine/markd…ions.py:_description_line)(..., None)" .-> s12
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/markdown_sections.md"
    click s3 "../modules/markdown_sections.md"
    click s6 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `combine_described` | `files: Versions`, `page: str`, `generated: str \| None`, `headings: tuple[str, ...]`, `known: Mapping[str, Any]`, `chosen: Iterable[str]` | - | - | `None`, `None`, `decide.result(...)` |
| `describe_page` | `markdown: str`, `docstring: str \| None`, `starts: Mapping[str, str] \| None` | - | - | `None`, `_describe(...)` |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |
| `_description_line` | `headings: Iterable[tuple[int, int, str]]` | - | - | `next(...)` |
| `next (src/llm_wiki_engine/markd…ions.py:_description_line)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| combine_described | describe_page | 370 | `describe_page(generated)` |
| describe_page | normalize_markdown | 1140 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| describe_page | _markdown_lines | 1141 | `_markdown_lines(text)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| describe_page | _description_line | 1146 | `_description_line(_headings(...))` |
| _description_line | next (src/llm_wiki_engine/markd…ions.py:_description_line) | 1080 | `next(..., None)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| external_call | `_description_line` | `next` | 1080 |
| step_limit | `combine_described` | `first 12 steps` | 0 |

## Behavior

This flow starts at `combine_described` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

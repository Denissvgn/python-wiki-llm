# describe_page

**Entry point:** `describe_page` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as describe_page
    participant p1 as _markdown_lines
    participant p2 as _headings
    participant p3 as _shown_docstring
    participant p4 as description_parts
    participant p5 as _describe
    participant p6 as normalize_markdown
    participant p7 as _description_line
    participant p8 as _first_line
    participant p9 as _block_lines
    participant p10 as _part_texts
    participant p11 as close_open_block
    participant p12 as trim_blank_lines
    participant p13 as _line_content
    participant p14 as _part_names
    participant p15 as _atx_heading
    participant p16 as DescribedPage
    participant p17 as _scan_blocks
    participant p18 as defaultdict
    participant p19 as names[…].append
    participant p20 as title.casefold (src/llm_wiki_engine/markd…sections.py:describe_page)
    participant p21 as Counter (src/llm_wiki_engine/markd…sections.py:describe_page)
    participant p22 as names.items (src/llm_wiki_engine/markd…sections.py:describe_page)
    participant p23 as len (src/llm_wiki_engine/markd…sections.py:describe_page)
    participant p24 as set (src/llm_wiki_engine/markd…sections.py:describe_page)
    participant p25 as description_parts(…).values
    participant p26 as next (src/llm_wiki_engine/markd…sections.py:describe_page)
    participant p27 as zip (src/llm_wiki_engine/markd…sections.py:describe_page)
    p0->>p1: _markdown_lines
    p0->>p2: _headings
    p0->>p3: _shown_docstring
    p0->>p4: description_parts
    p0->>p5: _describe
    p0->>p6: normalize_markdown
    p0->>p7: _description_line
    p0->>p8: _first_line
    p2->>p9: _block_lines
    p4->>p10: _part_texts
    p10->>p11: close_open_block
    p3->>p12: trim_blank_lines
    p1->>p13: _line_content
    p4->>p14: _part_names
    p2->>p15: _atx_heading
    p5->>p16: DescribedPage
    p9->>p17: _scan_blocks
    p0-->>p18: defaultdict(list)
    p0-->>p19: names[…].append(_first_line(...))
    p0-->>p20: title.casefold (src/llm_wiki_engine/markd…sections.py:describe_page)
    p0-->>p21: Counter (src/llm_wiki_engine/markd…sections.py:describe_page)(...)
    p0-->>p20: title.casefold (src/llm_wiki_engine/markd…sections.py:describe_page)
    p0-->>p22: names.items (src/llm_wiki_engine/markd…sections.py:describe_page)
    p0-->>p23: len (src/llm_wiki_engine/markd…sections.py:describe_page)(following)
    p0-->>p23: len (src/llm_wiki_engine/markd…sections.py:describe_page)(lines)
    p0-->>p20: title.casefold (src/llm_wiki_engine/markd…sections.py:describe_page)
    p0-->>p24: set (src/llm_wiki_engine/markd…sections.py:describe_page)(...)
    p0-->>p25: description_parts(…).values
    p0-->>p26: next (src/llm_wiki_engine/markd…sections.py:describe_page)(..., len(...))
    p0-->>p27: zip (src/llm_wiki_engine/markd…sections.py:describe_page)(rows, ends)
```

> Call sequence diagram shows 30 of 127 interactions; 97 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 45 (38 omitted); unresolved 6 of 47 (41 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 2 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 5 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 5 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_line_content` | 8 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_description_line` | 10 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_description_line` | 10 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 13 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 15 | - | unresolved | 11 |
> Omission summary shows 8 of 36 groups; 28 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 36; effect analysis evaluated: 35, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 35 source steps with known totals: observed: 115, emitted: 115, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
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
| `title.casefold (src/llm_wiki_engine/markd…ions.py:_description_line)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. describe_page"]
    s2["2. normalize_markdown"]
    s3["3. text.replace(…).replace"]
    s4["4. text.replace"]
    s5["5. _markdown_lines"]
    s6["6. re.findall"]
    s7["7. normalize_markdown"]
    s8["8. _line_content"]
    s9["9. line.endswith"]
    s10["10. _description_line"]
    s11["11. next (src/llm_wiki_engine/markd…ions.py:_description_line)"]
    s12["12. title.casefold (src/llm_wiki_engine/markd…ions.py:_description_line)"]
    s1 -->|"normalize_markdown(markdown)"| s2
    s2 -. "text.replace(…).replace('\r', '\n')" .-> s3
    s2 -. "text.replace('\r\n', '\n')" .-> s4
    s1 -->|"_markdown_lines(text)"| s5
    s5 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s6
    s5 -->|"normalize_markdown(markdown)"| s7
    s5 -->|"_line_content(line)"| s8
    s8 -. "line.endswith('\n')" .-> s9
    s1 -->|"_description_line(_headings(...))"| s10
    s10 -. "next (src/llm_wiki_engine/markd…ions.py:_description_line)(..., None)" .-> s11
    s10 -. "title.casefold (src/llm_wiki_engine/markd…ions.py:_description_line)(data not statically known)" .-> s12
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s5 "../modules/markdown_sections.md"
    click s7 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s10 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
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
| `title.casefold (src/llm_wiki_engine/markd…ions.py:_description_line)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| describe_page | normalize_markdown | 1220 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| describe_page | _markdown_lines | 1221 | `_markdown_lines(text)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |
| describe_page | _description_line | 1226 | `_description_line(_headings(...))` |
| _description_line | next (src/llm_wiki_engine/markd…ions.py:_description_line) | 1160 | `next(..., None)` |
| _description_line | title.casefold (src/llm_wiki_engine/markd…ions.py:_description_line) | 1164 | `title.casefold(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| external_call | `_description_line` | `next` | 1160 |
| unresolved_call | `_description_line` | `title.casefold` | 1164 |
| step_limit | `describe_page` | `first 12 steps` | 0 |

## Behavior

This flow starts at `describe_page` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

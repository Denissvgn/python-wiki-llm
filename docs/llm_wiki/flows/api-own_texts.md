# own_texts

**Entry point:** `own_texts` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as own_texts
    participant p1 as description_parts
    participant p2 as _Page
    participant p3 as is_placeholder_description
    participant p4 as _same
    participant p5 as _markdown_lines
    participant p6 as _part_texts
    participant p7 as _headings
    participant p8 as close_open_block
    participant p9 as _block_lines
    participant p10 as _part_names
    participant p11 as normalize_markdown
    participant p12 as _line_content
    participant p13 as trim_blank_lines
    participant p14 as _atx_heading
    participant p15 as _scan_blocks
    participant p16 as _first_line
    participant p17 as any (src/llm_wiki_cli/services…rge_conflicts.py:own_texts)
    participant p18 as known.get
    participant p19 as description_parts(…).get
    participant p20 as page.parts.items
    participant p21 as known.get(…).get
    participant p22 as heading.casefold
    participant p23 as page.cells.items
    participant p24 as title.lstrip
    participant p25 as page.own.items
    participant p26 as value.strip
    participant p27 as line.rstrip (src/llm_wiki_cli/services/merge_conflicts.py:_same)
    participant p28 as _AUTO_GENERATED_RE.match
    participant p29 as (…).strip().split
    p0->>p1: description_parts
    p0->>p2: _Page
    p0->>p3: is_placeholder_description
    p0->>p4: _same
    p1->>p5: _markdown_lines
    p1->>p6: _part_texts
    p1->>p7: _headings
    p6->>p8: close_open_block
    p7->>p9: _block_lines
    p1->>p10: _part_names
    p5->>p11: normalize_markdown
    p5->>p12: _line_content
    p6->>p13: trim_blank_lines
    p7->>p14: _atx_heading
    p8->>p15: _scan_blocks
    p9->>p16: _first_line
    p0-->>p17: any (src/llm_wiki_cli/services…rge_conflicts.py:own_texts)(...)
    p0-->>p18: known.get('description', (...))
    p0-->>p19: description_parts(…).get(name, '')
    p0-->>p20: page.parts.items
    p0-->>p21: known.get(…).get(row, (...))
    p0-->>p18: known.get(heading.casefold(...), {...})
    p0-->>p22: heading.casefold
    p0-->>p23: page.cells.items
    p0-->>p24: title.lstrip(' ')
    p0-->>p25: page.own.items
    p3-->>p26: value.strip
    p4-->>p27: line.rstrip (src/llm_wiki_cli/services/merge_conflicts.py:_same)
    p3-->>p28: _AUTO_GENERATED_RE.match(stripped)
    p4-->>p29: (…).strip().split('\n')
```

> Call sequence diagram shows 30 of 98 interactions; 68 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 34 (33 omitted); unresolved 13 of 44 (31 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 6 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 8 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_line_content` | 11 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_part_texts` | 13 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 16 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 16 | - | unresolved | 5 |
| `src/llm_wiki_engine/markdown_sections.py:close_open_block` | 15 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 1 |
| `src/llm_wiki_engine/markdown_sections.py:close_open_block` | 15 | - | unresolved | 1 |
> Omission summary shows 8 of 24 groups; 16 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 21; effect analysis evaluated: 20, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 21 source steps with known totals: observed: 83, emitted: 80, omitted: 3. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `own_texts` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_Page` | `available` | `partial` | `available` | `20` | `17` | `3` |
| `known.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `description_parts(…).get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `description_parts` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_markdown_lines` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `re.findall` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `normalize_markdown` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `text.replace(…).replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_line_content` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `line.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. own_texts"]
    s2["2. _Page"]
    s3["3. known.get"]
    s4["4. description_parts(…).get"]
    s5["5. description_parts"]
    s6["6. _markdown_lines"]
    s7["7. re.findall"]
    s8["8. normalize_markdown"]
    s9["9. text.replace(…).replace"]
    s10["10. text.replace"]
    s11["11. _line_content"]
    s12["12. line.endswith"]
    s1 -->|"_Page(markdown, headings, known, None)"| s2
    s1 -. "known.get('description', (...))" .-> s3
    s1 -. "description_parts(…).get(name, '')" .-> s4
    s1 -->|"description_parts(form)"| s5
    s5 -->|"_markdown_lines(text)"| s6
    s6 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s7
    s6 -->|"normalize_markdown(markdown)"| s8
    s8 -. "text.replace(…).replace('\r', '\n')" .-> s9
    s8 -. "text.replace('\r\n', '\n')" .-> s10
    s6 -->|"_line_content(line)"| s11
    s11 -. "line.endswith('\n')" .-> s12
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/merge_conflicts.md"
    click s5 "../modules/markdown_sections.md"
    click s6 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `own_texts` | `markdown: str`, `headings: tuple[str, ...]`, `known: Mapping[str, Any]` | - | - | `...` |
| `_Page` | `markdown: str`, `headings: tuple[str, ...]`, `known: Mapping[str, Any]`, `starts: Mapping[str, str] \| None` | `self.text`, `self.described`, `self.described.parts`, `self.described`, `self.text`, `self.described.text`, `self.described.start`, `self.described.after` | `self.text`, `self.described`, `self.parts`, `self.cells`, `self.own` | - |
| `known.get` | - | - | - | - |
| `description_parts(…).get` | - | - | - | - |
| `description_parts` | `text: str` | - | - | `_part_texts(...)` |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_line_content` | `line: str` | - | - | `...` |
| `line.endswith` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| own_texts | _Page | 325 | `_Page(markdown, headings, known, None)` |
| own_texts | known.get | 326 | `known.get('description', (...))` |
| own_texts | description_parts(…).get | 327 | `description_parts(form).get(name, '')` |
| own_texts | description_parts | 327 | `description_parts(form)` |
| description_parts | _markdown_lines | 1051 | `_markdown_lines(text)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `own_texts` | `known.get` | 326 |
| unresolved_call | `own_texts` | `description_parts(form).get` | 327 |
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| step_limit | `own_texts` | `first 12 steps` | 0 |

## Behavior

This flow starts at `own_texts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

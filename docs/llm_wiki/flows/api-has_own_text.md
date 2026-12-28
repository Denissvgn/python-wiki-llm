# has_own_text

**Entry point:** `has_own_text` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as has_own_text
    participant p1 as own_texts
    participant p2 as description_parts
    participant p3 as _markdown_lines
    participant p4 as _part_texts
    participant p5 as _headings
    participant p6 as close_open_block
    participant p7 as _block_lines
    participant p8 as _Page
    participant p9 as is_placeholder_description
    participant p10 as _same
    participant p11 as _part_names
    participant p12 as normalize_markdown
    participant p13 as _line_content
    participant p14 as trim_blank_lines
    participant p15 as _atx_heading
    participant p16 as _scan_blocks
    participant p17 as _first_line
    participant p18 as bool
    participant p19 as known.get
    participant p20 as description_parts(…).get
    participant p21 as page.parts.items
    participant p22 as known.get(…).get
    participant p23 as heading.casefold
    participant p24 as page.cells.items
    participant p25 as any (src/llm_wiki_cli/services…ge_conflicts.py:own_texts)
    participant p26 as title.lstrip
    participant p27 as page.own.items
    participant p28 as value.strip
    participant p29 as line.rstrip (src/llm_wiki_cli/services/merge_conflicts.py:_same)
    p0->>p1: own_texts
    p1->>p2: description_parts
    p2->>p3: _markdown_lines
    p2->>p4: _part_texts
    p2->>p5: _headings
    p4->>p6: close_open_block
    p5->>p7: _block_lines
    p1->>p8: _Page
    p1->>p9: is_placeholder_description
    p1->>p10: _same
    p2->>p11: _part_names
    p3->>p12: normalize_markdown
    p3->>p13: _line_content
    p4->>p14: trim_blank_lines
    p5->>p15: _atx_heading
    p6->>p16: _scan_blocks
    p7->>p17: _first_line
    p0-->>p18: bool(own_texts(...))
    p1-->>p19: known.get('description', (...))
    p1-->>p20: description_parts(…).get(name, '')
    p1-->>p21: page.parts.items
    p1-->>p22: known.get(…).get(row, (...))
    p1-->>p19: known.get(heading.casefold(...), {...})
    p1-->>p23: heading.casefold
    p1-->>p24: page.cells.items
    p1-->>p25: any (src/llm_wiki_cli/services…ge_conflicts.py:own_texts)(...)
    p1-->>p26: title.lstrip(' ')
    p1-->>p27: page.own.items
    p9-->>p28: value.strip
    p10-->>p29: line.rstrip (src/llm_wiki_cli/services/merge_conflicts.py:_same)
```

> Call sequence diagram shows 30 of 100 interactions; 70 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 35 (33 omitted); unresolved 11 of 44 (33 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 8 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 10 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_line_content` | 13 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_part_texts` | 15 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 18 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 18 | - | unresolved | 5 |
| `src/llm_wiki_engine/markdown_sections.py:close_open_block` | 17 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 1 |
| `src/llm_wiki_engine/markdown_sections.py:close_open_block` | 17 | - | unresolved | 1 |
> Omission summary shows 8 of 25 groups; 17 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 22; effect analysis evaluated: 21, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 22 source steps with known totals: observed: 87, emitted: 84, omitted: 3. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `has_own_text` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `bool` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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

```mermaid
flowchart LR
    s1["1. has_own_text"]
    s2["2. bool"]
    s3["3. own_texts"]
    s4["4. _Page"]
    s5["5. known.get"]
    s6["6. description_parts(…).get"]
    s7["7. description_parts"]
    s8["8. _markdown_lines"]
    s9["9. re.findall"]
    s10["10. normalize_markdown"]
    s11["11. text.replace(…).replace"]
    s12["12. text.replace"]
    s1 -. "bool(own_texts(...))" .-> s2
    s1 -->|"own_texts(markdown, headings, known)"| s3
    s3 -->|"_Page(markdown, headings, known, None)"| s4
    s3 -. "known.get('description', (...))" .-> s5
    s3 -. "description_parts(…).get(name, '')" .-> s6
    s3 -->|"description_parts(form)"| s7
    s7 -->|"_markdown_lines(text)"| s8
    s8 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s9
    s8 -->|"normalize_markdown(markdown)"| s10
    s10 -. "text.replace(…).replace('\r', '\n')" .-> s11
    s10 -. "text.replace('\r\n', '\n')" .-> s12
    click s1 "../modules/merge_conflicts.md"
    click s3 "../modules/merge_conflicts.md"
    click s4 "../modules/merge_conflicts.md"
    click s7 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s10 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `has_own_text` | `markdown: str`, `headings: tuple[str, ...]`, `known: Mapping[str, Any]` | - | - | `bool(...)` |
| `bool` | - | - | - | - |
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

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| has_own_text | bool | 335 | `bool(own_texts(...))` |
| has_own_text | own_texts | 335 | `own_texts(markdown, headings, known)` |
| own_texts | _Page | 325 | `_Page(markdown, headings, known, None)` |
| own_texts | known.get | 326 | `known.get('description', (...))` |
| own_texts | description_parts(…).get | 327 | `description_parts(form).get(name, '')` |
| own_texts | description_parts | 327 | `description_parts(form)` |
| description_parts | _markdown_lines | 1051 | `_markdown_lines(text)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |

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
| step_limit | `has_own_text` | `first 12 steps` | 0 |

## Behavior

This flow starts at `has_own_text` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

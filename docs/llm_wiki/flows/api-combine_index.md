# combine_index

**Entry point:** `combine_index` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as combine_index
    participant p1 as index_custom_sections
    participant p2 as with_index_custom_sections
    participant p3 as _Choice
    participant p4 as _combine_parts
    participant p5 as _index_custom_sections
    participant p6 as _markdown_lines
    participant p7 as _index_sections
    participant p8 as _headings
    participant p9 as _block_lines
    participant p10 as trim_blank_lines
    participant p11 as is_generated_index_section
    participant p12 as _IndexSection
    participant p13 as normalize_markdown
    participant p14 as _line_content
    participant p15 as _atx_heading
    participant p16 as _first_line
    participant p17 as _scan_blocks
    participant p18 as dict.fromkeys
    participant p19 as page.partition
    participant p20 as choose.result
    participant p21 as '\n'.join (src/llm_wiki_engine/markd….py:index_custom_sections)
    participant p22 as lines[…].startswith (src/llm_wiki_engine/markd…ith_index_custom_sections)
    participant p23 as choose
    participant p24 as name.lstrip
    participant p25 as '\n'.join (src/llm_wiki_engine/markd…ith_index_custom_sections)
    participant p26 as ours.get
    participant p27 as theirs.get
    participant p28 as text.split
    participant p29 as base.get
    participant p30 as sections.items
    p0->>p1: index_custom_sections
    p0->>p2: with_index_custom_sections
    p0->>p3: _Choice
    p0->>p4: _combine_parts
    p1->>p5: _index_custom_sections
    p5->>p6: _markdown_lines
    p5->>p7: _index_sections
    p7->>p8: _headings
    p8->>p9: _block_lines
    p5->>p10: trim_blank_lines
    p5->>p11: is_generated_index_section
    p5->>p12: _IndexSection
    p6->>p13: normalize_markdown
    p6->>p14: _line_content
    p8->>p15: _atx_heading
    p9->>p16: _first_line
    p9->>p17: _scan_blocks
    p4-->>p18: dict.fromkeys((...))
    p0-->>p19: page.partition('\n')
    p0-->>p20: choose.result(with_index_custom_sections(...))
    p1-->>p21: '\n'.join (src/llm_wiki_engine/markd….py:index_custom_sections)(section.body)
    p2-->>p22: lines[…].startswith (src/llm_wiki_engine/markd…ith_index_custom_sections)(' ')
    p4-->>p23: choose((...), ours.get(...), theirs.get(...), ..., ..., ...)
    p4-->>p24: name.lstrip(' ')
    p2-->>p25: '\n'.join (src/llm_wiki_engine/markd…ith_index_custom_sections)(first)
    p4-->>p26: ours.get(name, '')
    p4-->>p27: theirs.get(name, '')
    p2-->>p28: text.split('\n')
    p4-->>p29: base.get(name, '')
    p2-->>p30: sections.items
```

> Call sequence diagram shows 30 of 103 interactions; 73 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 29 (28 omitted); unresolved 12 of 48 (36 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 6 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 8 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_line_content` | 11 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_index_sections` | 13 | - | external | 5 |
| `src/llm_wiki_engine/markdown_sections.py:_index_sections` | 13 | - | unresolved | 5 |
| `src/llm_wiki_engine/markdown_sections.py:_headings` | 17 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 19 | - | unresolved | 11 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 19 | - | external | 17 |
> Omission summary shows 8 of 22 groups; 14 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 27; effect analysis evaluated: 25, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 25 source steps with known totals: observed: 96, emitted: 96, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `combine_index` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `page.partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_Choice` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `index_custom_sections` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_index_custom_sections` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_markdown_lines` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `re.findall` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `normalize_markdown` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `text.replace(…).replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_line_content` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `line.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. combine_index"]
    s2["2. page.partition"]
    s3["3. _Choice"]
    s4["4. index_custom_sections"]
    s5["5. _index_custom_sections"]
    s6["6. _markdown_lines"]
    s7["7. re.findall"]
    s8["8. normalize_markdown"]
    s9["9. text.replace(…).replace"]
    s10["10. text.replace"]
    s11["11. _line_content"]
    s12["12. line.endswith"]
    s1 -. "page.partition('\n')" .-> s2
    s1 -->|"_Choice(data not statically known)"| s3
    s1 -->|"index_custom_sections(text, known)"| s4
    s4 -->|"_index_custom_sections(markdown, generated)"| s5
    s5 -->|"_markdown_lines(new_markdown)"| s6
    s6 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s7
    s6 -->|"normalize_markdown(markdown)"| s8
    s8 -. "text.replace(…).replace('\r', '\n')" .-> s9
    s8 -. "text.replace('\r\n', '\n')" .-> s10
    s6 -->|"_line_content(line)"| s11
    s11 -. "line.endswith('\n')" .-> s12
    b0["mutation sections.pop"]
    s5 -. "mutation sections.pop" .-> b0
    b1["mutation preserved.insert"]
    s5 -. "mutation preserved.insert" .-> b1
    click s1 "../modules/merge_conflicts.md"
    click s3 "../modules/merge_conflicts.md"
    click s4 "../modules/markdown_sections.md"
    click s5 "../modules/markdown_sections.md"
    click s6 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `combine_index` | `files: Versions`, `page: str`, `chosen: Iterable[str]`, `generated: str \| None` | - | - | `choose.result(...)` |
| `page.partition` | - | - | - | - |
| `_Choice` | - | - | `self.undecided`, `self.lost`, `self.writers` | - |
| `index_custom_sections` | `markdown: str`, `generated: str` | - | `found[...]` | `found` |
| `_index_custom_sections` | `old_markdown: str`, `new_markdown: str` | `_INDEX_GENERATED_HEADINGS`, `_INDEX_INTROS` | - | `preserved` |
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
| combine_index | page.partition | 242 | `page.partition('\n')` |
| combine_index | _Choice | 242 | `_Choice(data not statically known)` |
| combine_index | index_custom_sections | 243 | `index_custom_sections(text, known)` |
| index_custom_sections | _index_custom_sections | 1482 | `_index_custom_sections(markdown, generated)` |
| _index_custom_sections | _markdown_lines | 1453 | `_markdown_lines(new_markdown)` |
| _markdown_lines | re.findall | 286 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 286 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _markdown_lines | _line_content | 287 | `_line_content(line)` |
| _line_content | line.endswith | 280 | `line.endswith('\n')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `sections.pop` | `_index_custom_sections` | 1459 |
| mutation | `preserved.insert` | `_index_custom_sections` | 1471 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `combine_index` | `page.partition` | 242 |
| external_call | `_markdown_lines` | `re.findall` | 286 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `_line_content` | `line.endswith` | 280 |
| step_limit | `combine_index` | `first 12 steps` | 0 |
| truncated_flow | `combine_index` | `depth limit` | 0 |

## Behavior

This flow starts at `combine_index` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

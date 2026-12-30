# section_bounds

**Entry point:** `section_bounds` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as section_bounds
    participant p1 as _level_two_bounds
    participant p2 as _headings
    participant p3 as _block_lines
    participant p4 as _atx_heading
    participant p5 as _first_line
    participant p6 as _scan_blocks
    participant p7 as next (src/llm_wiki_engine/markd…sections.py:section_bounds)
    participant p8 as heading.casefold
    participant p9 as iter
    participant p10 as found.append
    participant p11 as title.casefold
    participant p12 as len (src/llm_wiki_engine/markd…tions.py:_level_two_bounds)
    participant p13 as line.rstrip
    participant p14 as enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)
    participant p15 as heading[…].casefold
    participant p16 as enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p17 as len (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p18 as zip
    participant p19 as is_section
    participant p20 as marks.append
    participant p21 as (…).get
    participant p22 as any
    participant p23 as range
    participant p24 as match[…].strip
    participant p25 as _FENCE_OPEN_RE.fullmatch (src/llm_wiki_engine/markd…n_sections.py:_block_lines)
    participant p26 as closing.get
    p0->>p1: _level_two_bounds
    p1->>p2: _headings
    p2->>p3: _block_lines
    p2->>p4: _atx_heading
    p3->>p5: _first_line
    p3->>p6: _scan_blocks
    p0-->>p7: next (src/llm_wiki_engine/markd…sections.py:section_bounds)(iter(...), None)
    p1-->>p8: heading.casefold
    p0-->>p9: iter(_level_two_bounds(...))
    p1-->>p10: found.append((...))
    p1-->>p11: title.casefold
    p1-->>p10: found.append((...))
    p1-->>p12: len (src/llm_wiki_engine/markd…tions.py:_level_two_bounds)(lines)
    p2-->>p13: line.rstrip('\r\n')
    p2-->>p14: enumerate (src/llm_wiki_engine/markdown_sections.py:_headings)(plain)
    p3-->>p15: heading[…].casefold
    p3-->>p16: enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p3-->>p17: len (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p3-->>p18: zip(titles, ends)
    p3-->>p19: is_section(title, ...)
    p3-->>p20: marks.append((...))
    p3-->>p21: (…).get((...))
    p3-->>p20: marks.append((...))
    p3-->>p22: any(...)
    p3-->>p23: range(start, ...)
    p3-->>p24: match[…].strip
    p3-->>p16: enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)
    p3-->>p25: _FENCE_OPEN_RE.fullmatch (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(line)
    p3-->>p17: len (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(fences)
    p3-->>p26: closing.get(opening, 0)
```

> Call sequence diagram shows 30 of 62 interactions; 32 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 29 (18 omitted); unresolved 13 of 25 (12 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 8 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 11 | - | unresolved | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_atx_heading` | 11 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 23 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_first_line` | 23 | - | external | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 28 | - | external | 3 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 28 | - | unresolved | 5 |
| `src/llm_wiki_engine/markdown_sections.py:_block_lines` | 8 | - | external | 10 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 9, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 9 source steps with known totals: observed: 36, emitted: 36, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. section_bounds"]
    s2["2. next (src/llm_wiki_engine/markd…sections.py:section_bounds)"]
    s3["3. iter"]
    s4["4. _level_two_bounds"]
    s5["5. heading.casefold"]
    s6["6. _headings"]
    s7["7. line.rstrip"]
    s8["8. _block_lines"]
    s9["9. heading[…].casefold"]
    s10["10. enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)"]
    s11["11. _atx_heading"]
    s12["12. _ATX_HEADING_RE.fullmatch"]
    s1 -. "next (src/llm_wiki_engine/markd…sections.py:section_bounds)(iter(...), None)" .-> s2
    s1 -. "iter(_level_two_bounds(...))" .-> s3
    s1 -->|"_level_two_bounds(lines, heading, sections)"| s4
    s4 -. "heading.casefold(data not statically known)" .-> s5
    s4 -->|"_headings(lines, lacking=...)"| s6
    s6 -. "line.rstrip('\r\n')" .-> s7
    s6 -->|"_block_lines(plain, is_section, lacking)"| s8
    s8 -. "heading[…].casefold(data not statically known)" .-> s9
    s8 -. "enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)(lines)" .-> s10
    s8 -->|"_atx_heading(line)"| s11
    s11 -. "_ATX_HEADING_RE.fullmatch(line)" .-> s12
    b0["mutation found.append"]
    s4 -. "mutation found.append" .-> b0
    b1["mutation found.append"]
    s4 -. "mutation found.append" .-> b1
    b2["mutation marks.append"]
    s8 -. "mutation marks.append" .-> b2
    b3["mutation marks.append"]
    s8 -. "mutation marks.append" .-> b3
    b4["mutation hidden.update"]
    s8 -. "mutation hidden.update" .-> b4
    click s1 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s6 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `section_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `next(...)` |
| `next (src/llm_wiki_engine/markd…sections.py:section_bounds)` | - | - | - | - |
| `iter` | - | - | - | - |
| `_level_two_bounds` | `lines: list[str]`, `heading: str`, `sections: Collection[str]` | - | - | `found` |
| `heading.casefold` | - | - | - | - |
| `_headings` | `lines: list[str]`, `is_section: Callable[[str, list[str]], bool] \| None`, `lacking: Mapping[tuple[int, str], Collection[str]] \| None` | - | - | `...` |
| `line.rstrip` | - | - | - | - |
| `_block_lines` | `lines: list[str]`, `is_section: Callable[[str, list[str]], bool] \| None`, `lacking: Mapping[tuple[int, str], Collection[str]] \| None` | - | `closing[...]` | `hidden` |
| `heading[…].casefold` | - | - | - | - |
| `enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines)` | - | - | - | - |
| `_atx_heading` | `line: str` | - | - | `None`, `(...)` |
| `_ATX_HEADING_RE.fullmatch` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| section_bounds | next (src/llm_wiki_engine/markd…sections.py:section_bounds) | 1054 | `next(iter(...), None)` |
| section_bounds | iter | 1054 | `iter(_level_two_bounds(...))` |
| section_bounds | _level_two_bounds | 1054 | `_level_two_bounds(lines, heading, sections)` |
| _level_two_bounds | heading.casefold | 1018 | `heading.casefold(data not statically known)` |
| _level_two_bounds | _headings | 1021 | `_headings(lines, lacking=...)` |
| _headings | line.rstrip | 1002 | `line.rstrip('\r\n')` |
| _headings | _block_lines | 1003 | `_block_lines(plain, is_section, lacking)` |
| _block_lines | heading[…].casefold | 867 | `heading[1].casefold(data not statically known)` |
| _block_lines | enumerate (src/llm_wiki_engine/markd…n_sections.py:_block_lines) | 868 | `enumerate(lines)` |
| _block_lines | _atx_heading | 871 | `_atx_heading(line)` |
| _atx_heading | _ATX_HEADING_RE.fullmatch | 309 | `_ATX_HEADING_RE.fullmatch(line)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `found.append` | `_level_two_bounds` | 1027 |
| mutation | `found.append` | `_level_two_bounds` | 1030 |
| mutation | `marks.append` | `_block_lines` | 881 |
| mutation | `marks.append` | `_block_lines` | 884 |
| mutation | `hidden.update` | `_block_lines` | 926 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `section_bounds` | `next` | 1054 |
| external_call | `section_bounds` | `iter` | 1054 |
| unresolved_call | `_level_two_bounds` | `heading.casefold` | 1018 |
| unresolved_call | `_headings` | `line.rstrip` | 1002 |
| unresolved_call | `_block_lines` | `heading[1].casefold` | 867 |
| external_call | `_block_lines` | `enumerate` | 868 |
| unresolved_call | `_atx_heading` | `_ATX_HEADING_RE.fullmatch` | 309 |
| step_limit | `section_bounds` | `first 12 steps` | 0 |

## Behavior

This flow starts at `section_bounds` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

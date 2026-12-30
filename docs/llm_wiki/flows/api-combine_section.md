# combine_section

**Entry point:** `combine_section` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md), [wiki_media](../modules/wiki_media.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as combine_section
    participant p1 as exact_section_body
    participant p2 as _Choice.result
    participant p3 as preserve_level_two_section_exact
    participant p4 as _Choice
    participant p5 as Combined
    participant p6 as _exact_section
    participant p7 as mask_fenced_code_blocks
    participant p8 as _fence_marker
    participant p9 as _mask_line
    participant p10 as tuple
    participant p11 as choose
    participant p12 as is_generated
    participant p13 as page.rstrip
    participant p14 as text[…].partition(…)[…].strip
    participant p15 as text[…].partition
    participant p16 as slice (src/llm_wiki_engine/markd…ve_level_two_section_exact)
    participant p17 as slice (src/llm_wiki_engine/markd…ions.py:exact_section_body)
    participant p18 as re.compile
    participant p19 as re.escape
    participant p20 as pattern.search
    participant p21 as match.span
    participant p22 as content.splitlines
    participant p23 as masked.append
    participant p24 as ''.join
    participant p25 as line.lstrip
    p0->>p1: exact_section_body
    p0->>p2: _Choice.result
    p0->>p3: preserve_level_two_section_exact
    p0->>p4: _Choice
    p0->>p5: Combined
    p1->>p6: _exact_section
    p6->>p7: mask_fenced_code_blocks
    p7->>p8: _fence_marker
    p7->>p9: _mask_line
    p2-->>p10: tuple(self.undecided)
    p0-->>p11: choose((...), ..., ..., base, ..., ...)
    p0-->>p12: is_generated(text)
    p0-->>p13: page.rstrip
    p1-->>p14: text[…].partition(…)[…].strip
    p1-->>p15: text[…].partition('\n')
    p2-->>p10: tuple(self.lost)
    p3-->>p16: slice (src/llm_wiki_engine/markd…ve_level_two_section_exact)(...)
    p1-->>p17: slice (src/llm_wiki_engine/markd…ions.py:exact_section_body)(...)
    p3-->>p16: slice (src/llm_wiki_engine/markd…ve_level_two_section_exact)(...)
    p6-->>p18: re.compile(...)
    p6-->>p19: re.escape(heading)
    p6-->>p20: pattern.search(mask_fenced_code_blocks(...))
    p6-->>p20: pattern.search(text)
    p6-->>p21: match.span
    p7-->>p22: content.splitlines(keepends=True)
    p7-->>p23: masked.append(_mask_line(...))
    p7-->>p23: masked.append(_mask_line(...))
    p7-->>p23: masked.append(line)
    p7-->>p24: ''.join(masked)
    p8-->>p25: line.lstrip
```

> Call sequence diagram shows 30 of 49 interactions; 19 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 14 (7 omitted); unresolved 14 of 20 (6 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 10 | - | unresolved | 4 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 10 | - | external | 4 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 21 | - | unresolved | 2 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 21 | - | external | 3 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 8 | [src/llm_wiki_engine/wiki_media.py](../modules/wiki_media.md) | internal | 1 |
| `src/llm_wiki_cli/services/merge_conflicts.py:combine_section` | 1 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_cli/services/merge_conflicts.py:_Choice.result` | 42 | [src/llm_wiki_cli/services/merge_conflicts.py](../modules/merge_conflicts.md) | internal | 1 |
| `src/llm_wiki_engine/markdown_sections.py:preserve_level_two_section_exact` | 46 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 16; effect analysis evaluated: 14, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 14 source steps with known totals: observed: 56, emitted: 56, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `combine_section` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_Choice` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `exact_section_body` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_exact_section` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `re.compile` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `re.escape` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `pattern.search` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `mask_fenced_code_blocks` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `content.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_fence_marker` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `line.lstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `stripped.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. combine_section"]
    s2["2. _Choice"]
    s3["3. exact_section_body"]
    s4["4. _exact_section"]
    s5["5. re.compile"]
    s6["6. re.escape"]
    s7["7. pattern.search"]
    s8["8. mask_fenced_code_blocks"]
    s9["9. content.splitlines"]
    s10["10. _fence_marker"]
    s11["11. line.lstrip"]
    s12["12. stripped.startswith"]
    s1 -->|"_Choice(data not statically known)"| s2
    s1 -->|"exact_section_body(text, heading)"| s3
    s3 -->|"_exact_section(text, heading)"| s4
    s4 -. "re.compile(...)" .-> s5
    s4 -. "re.escape(heading)" .-> s6
    s4 -. "pattern.search(mask_fenced_code_blocks(...))" .-> s7
    s4 -->|"mask_fenced_code_blocks(text)"| s8
    s8 -. "content.splitlines(keepends=True)" .-> s9
    s8 -->|"_fence_marker(line)"| s10
    s10 -. "line.lstrip(data not statically known)" .-> s11
    s10 -. "stripped.startswith('#96;#96;#96;')" .-> s12
    b0["mutation masked.append"]
    s8 -. "mutation masked.append" .-> b0
    b1["mutation masked.append"]
    s8 -. "mutation masked.append" .-> b1
    b2["mutation masked.append"]
    s8 -. "mutation masked.append" .-> b2
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/merge_conflicts.md"
    click s3 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
    click s8 "../modules/wiki_media.md"
    click s10 "../modules/wiki_media.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `combine_section` | `files: Versions`, `page: str`, `heading: str`, `is_generated: Callable[[str], bool]`, `chosen: Iterable[str]` | - | - | `Combined(...)`, `choose.result(...)` |
| `_Choice` | - | - | `self.undecided`, `self.lost`, `self.writers` | - |
| `exact_section_body` | `text: str`, `heading: str` | - | - | `...` |
| `_exact_section` | `text: str`, `heading: str` | - | - | `...` |
| `re.compile` | - | - | - | - |
| `re.escape` | - | - | - | - |
| `pattern.search` | - | - | - | - |
| `mask_fenced_code_blocks` | `content: str` | - | - | `...` |
| `content.splitlines` | - | - | - | - |
| `_fence_marker` | `line: str` | - | - | `(...)`, `(...)`, `None` |
| `line.lstrip` | - | - | - | - |
| `stripped.startswith` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| combine_section | _Choice | 210 | `_Choice(data not statically known)` |
| combine_section | exact_section_body | 211 | `exact_section_body(text, heading)` |
| exact_section_body | _exact_section | 1361 | `_exact_section(text, heading)` |
| _exact_section | re.compile | 1350 | `re.compile(...)` |
| _exact_section | re.escape | 1351 | `re.escape(heading)` |
| _exact_section | pattern.search | 1354 | `pattern.search(mask_fenced_code_blocks(...))` |
| _exact_section | mask_fenced_code_blocks | 1354 | `mask_fenced_code_blocks(text)` |
| mask_fenced_code_blocks | content.splitlines | 138 | `content.splitlines(keepends=True)` |
| mask_fenced_code_blocks | _fence_marker | 139 | `_fence_marker(line)` |
| _fence_marker | line.lstrip | 255 | `line.lstrip(data not statically known)` |
| _fence_marker | stripped.startswith | 256 | `stripped.startswith('```')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `masked.append` | `mask_fenced_code_blocks` | 141 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 152 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 154 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_exact_section` | `re.compile` | 1350 |
| external_call | `_exact_section` | `re.escape` | 1351 |
| unresolved_call | `_exact_section` | `pattern.search` | 1354 |
| unresolved_call | `mask_fenced_code_blocks` | `content.splitlines` | 138 |
| unresolved_call | `_fence_marker` | `line.lstrip` | 255 |
| unresolved_call | `_fence_marker` | `stripped.startswith` | 256 |
| step_limit | `combine_section` | `first 12 steps` | 0 |

## Behavior

This flow starts at `combine_section` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

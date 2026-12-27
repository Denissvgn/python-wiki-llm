# preserve_level_two_section_exact

**Entry point:** `preserve_level_two_section_exact` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [wiki_media](../modules/wiki_media.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preserve_level_two_section_exact
    participant p1 as mask_fenced_code_blocks
    participant p2 as _fence_marker
    participant p3 as _mask_line
    participant p4 as re.compile
    participant p5 as pattern.search
    participant p6 as re.escape
    participant p7 as slice
    participant p8 as old_match.span
    participant p9 as new_match.span
    participant p10 as new_match.start
    participant p11 as new_match.end
    participant p12 as content.splitlines
    participant p13 as masked.append
    participant p14 as ''.join
    participant p15 as line.lstrip
    participant p16 as line.endswith
    participant p17 as stripped.startswith
    participant p18 as len (src/llm_wiki_engine/wiki_media.py:_mask_line)
    participant p19 as len (src/llm_wiki_engine/wiki_media.py:_fence_marker)
    participant p20 as stripped.lstrip
    p0->>p1: mask_fenced_code_blocks
    p1->>p2: _fence_marker
    p1->>p3: _mask_line
    p0-->>p4: re.compile(...)
    p0-->>p5: pattern.search(mask_fenced_code_blocks(...))
    p0-->>p6: re.escape(heading)
    p0-->>p5: pattern.search(text)
    p0-->>p7: slice(...)
    p0-->>p8: old_match.span
    p0-->>p7: slice(...)
    p0-->>p9: new_match.span
    p0-->>p10: new_match.start
    p0-->>p11: new_match.end
    p1-->>p12: content.splitlines(keepends=True)
    p1-->>p13: masked.append(_mask_line(...))
    p1-->>p13: masked.append(_mask_line(...))
    p1-->>p13: masked.append(line)
    p1-->>p14: ''.join(masked)
    p2-->>p15: line.lstrip
    p3-->>p16: line.endswith('\r\n')
    p2-->>p17: stripped.startswith('```')
    p3-->>p18: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p2-->>p19: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)
    p3-->>p16: line.endswith((...))
    p2-->>p19: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))
    p3-->>p18: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p2-->>p20: stripped.lstrip('`')
    p3-->>p18: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p2-->>p17: stripped.startswith('~~~')
    p2-->>p19: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)
```

> Call sequence diagram shows 30 of 33 interactions; 3 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 11 (1 omitted); unresolved 17 of 18 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 7 | - | external | 1 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 7 | - | unresolved | 1 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 5 | [src/llm_wiki_engine/wiki_media.py](../modules/wiki_media.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 5, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 23, emitted: 23, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. preserve_level_two_section_exact"]
    s2["2. re.compile"]
    s3["3. re.escape"]
    s4["4. pattern.search"]
    s5["5. mask_fenced_code_blocks"]
    s6["6. content.splitlines"]
    s7["7. _fence_marker"]
    s8["8. line.lstrip"]
    s9["9. stripped.startswith"]
    s10["10. len (src/llm_wiki_engine/wiki_media.py:_fence_marker)"]
    s11["11. len (src/llm_wiki_engine/wiki_media.py:_fence_marker)"]
    s12["12. stripped.lstrip"]
    s1 -. "re.compile(...)" .-> s2
    s1 -. "re.escape(heading)" .-> s3
    s1 -. "pattern.search(mask_fenced_code_blocks(...))" .-> s4
    s1 -->|"mask_fenced_code_blocks(text)"| s5
    s5 -. "content.splitlines(keepends=True)" .-> s6
    s5 -->|"_fence_marker(line)"| s7
    s7 -. "line.lstrip(data not statically known)" .-> s8
    s7 -. "stripped.startswith('#96;#96;#96;')" .-> s9
    s7 -. "len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)" .-> s10
    s7 -. "len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))" .-> s11
    s7 -. "stripped.lstrip('#96;')" .-> s12
    b0["mutation masked.append"]
    s5 -. "mutation masked.append" .-> b0
    b1["mutation masked.append"]
    s5 -. "mutation masked.append" .-> b1
    b2["mutation masked.append"]
    s5 -. "mutation masked.append" .-> b2
    click s1 "../modules/markdown_sections.md"
    click s5 "../modules/wiki_media.md"
    click s7 "../modules/wiki_media.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preserve_level_two_section_exact` | `existing: str`, `generated: str`, `heading: str` | - | - | `generated`, `generated`, `...` |
| `re.compile` | - | - | - | - |
| `re.escape` | - | - | - | - |
| `pattern.search` | - | - | - | - |
| `mask_fenced_code_blocks` | `content: str` | - | - | `...` |
| `content.splitlines` | - | - | - | - |
| `_fence_marker` | `line: str` | - | - | `(...)`, `(...)`, `None` |
| `line.lstrip` | - | - | - | - |
| `stripped.startswith` | - | - | - | - |
| `len (src/llm_wiki_engine/wiki_media.py:_fence_marker)` | - | - | - | - |
| `len (src/llm_wiki_engine/wiki_media.py:_fence_marker)` | - | - | - | - |
| `stripped.lstrip` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preserve_level_two_section_exact | re.compile | 732 | `re.compile(...)` |
| preserve_level_two_section_exact | re.escape | 733 | `re.escape(heading)` |
| preserve_level_two_section_exact | pattern.search | 737 | `pattern.search(mask_fenced_code_blocks(...))` |
| preserve_level_two_section_exact | mask_fenced_code_blocks | 737 | `mask_fenced_code_blocks(text)` |
| mask_fenced_code_blocks | content.splitlines | 138 | `content.splitlines(keepends=True)` |
| mask_fenced_code_blocks | _fence_marker | 139 | `_fence_marker(line)` |
| _fence_marker | line.lstrip | 255 | `line.lstrip(data not statically known)` |
| _fence_marker | stripped.startswith | 256 | `stripped.startswith('```')` |
| _fence_marker | len (src/llm_wiki_engine/wiki_media.py:_fence_marker) | 257 | `len(stripped)` |
| _fence_marker | len (src/llm_wiki_engine/wiki_media.py:_fence_marker) | 257 | `len(stripped.lstrip(...))` |
| _fence_marker | stripped.lstrip | 257 | `stripped.lstrip('`')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `masked.append` | `mask_fenced_code_blocks` | 141 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 152 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 154 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `preserve_level_two_section_exact` | `re.compile` | 732 |
| external_call | `preserve_level_two_section_exact` | `re.escape` | 733 |
| unresolved_call | `preserve_level_two_section_exact` | `pattern.search` | 737 |
| unresolved_call | `mask_fenced_code_blocks` | `content.splitlines` | 138 |
| unresolved_call | `_fence_marker` | `line.lstrip` | 255 |
| unresolved_call | `_fence_marker` | `stripped.startswith` | 256 |
| unresolved_call | `_fence_marker` | `stripped.lstrip` | 257 |
| step_limit | `preserve_level_two_section_exact` | `first 12 steps` | 0 |

## Behavior

This flow starts at `preserve_level_two_section_exact` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

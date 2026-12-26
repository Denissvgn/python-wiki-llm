# exact_section_body

**Entry point:** `exact_section_body` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [wiki_media](../modules/wiki_media.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as exact_section_body
    participant p1 as _exact_section
    participant p2 as mask_fenced_code_blocks
    participant p3 as _fence_marker
    participant p4 as _mask_line
    participant p5 as slice
    participant p6 as text[…].partition(…)[…].strip
    participant p7 as text[…].partition
    participant p8 as re.compile
    participant p9 as re.escape
    participant p10 as pattern.search
    participant p11 as match.span
    participant p12 as content.splitlines
    participant p13 as masked.append
    participant p14 as ''.join
    participant p15 as line.lstrip
    participant p16 as line.endswith
    participant p17 as stripped.startswith
    participant p18 as len (src/llm_wiki_engine/wiki_media.py:_mask_line)
    participant p19 as len (src/llm_wiki_engine/wiki_media.py:_fence_marker)
    participant p20 as stripped.lstrip
    p0->>p1: _exact_section
    p1->>p2: mask_fenced_code_blocks
    p2->>p3: _fence_marker
    p2->>p4: _mask_line
    p0-->>p5: slice(...)
    p0-->>p6: text[…].partition(…)[…].strip
    p0-->>p7: text[…].partition('\n')
    p1-->>p8: re.compile(...)
    p1-->>p9: re.escape(heading)
    p1-->>p10: pattern.search(mask_fenced_code_blocks(...))
    p1-->>p10: pattern.search(text)
    p1-->>p11: match.span
    p2-->>p12: content.splitlines(keepends=True)
    p2-->>p13: masked.append(_mask_line(...))
    p2-->>p13: masked.append(_mask_line(...))
    p2-->>p13: masked.append(line)
    p2-->>p14: ''.join(masked)
    p3-->>p15: line.lstrip
    p4-->>p16: line.endswith('\r\n')
    p3-->>p17: stripped.startswith('```')
    p4-->>p18: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p19: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)
    p4-->>p16: line.endswith((...))
    p3-->>p19: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))
    p4-->>p18: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p20: stripped.lstrip('`')
    p4-->>p18: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p17: stripped.startswith('~~~')
    p3-->>p19: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)
    p3-->>p19: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))
```

> Call sequence diagram shows 30 of 32 interactions; 2 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 10 (0 omitted); unresolved 16 of 17 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 8 | - | unresolved | 1 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 6 | [src/llm_wiki_engine/wiki_media.py](../modules/wiki_media.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 6, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 23, emitted: 23, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. exact_section_body"]
    s2["2. _exact_section"]
    s3["3. re.compile"]
    s4["4. re.escape"]
    s5["5. pattern.search"]
    s6["6. mask_fenced_code_blocks"]
    s7["7. content.splitlines"]
    s8["8. _fence_marker"]
    s9["9. line.lstrip"]
    s10["10. stripped.startswith"]
    s11["11. len (src/llm_wiki_engine/wiki_media.py:_fence_marker)"]
    s12["12. len (src/llm_wiki_engine/wiki_media.py:_fence_marker)"]
    s1 -->|"_exact_section(text, heading)"| s2
    s2 -. "re.compile(...)" .-> s3
    s2 -. "re.escape(heading)" .-> s4
    s2 -. "pattern.search(mask_fenced_code_blocks(...))" .-> s5
    s2 -->|"mask_fenced_code_blocks(text)"| s6
    s6 -. "content.splitlines(keepends=True)" .-> s7
    s6 -->|"_fence_marker(line)"| s8
    s8 -. "line.lstrip(data not statically known)" .-> s9
    s8 -. "stripped.startswith('#96;#96;#96;')" .-> s10
    s8 -. "len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)" .-> s11
    s8 -. "len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))" .-> s12
    b0["mutation masked.append"]
    s6 -. "mutation masked.append" .-> b0
    b1["mutation masked.append"]
    s6 -. "mutation masked.append" .-> b1
    b2["mutation masked.append"]
    s6 -. "mutation masked.append" .-> b2
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s6 "../modules/wiki_media.md"
    click s8 "../modules/wiki_media.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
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
| `len (src/llm_wiki_engine/wiki_media.py:_fence_marker)` | - | - | - | - |
| `len (src/llm_wiki_engine/wiki_media.py:_fence_marker)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| exact_section_body | _exact_section | 1282 | `_exact_section(text, heading)` |
| _exact_section | re.compile | 1271 | `re.compile(...)` |
| _exact_section | re.escape | 1272 | `re.escape(heading)` |
| _exact_section | pattern.search | 1275 | `pattern.search(mask_fenced_code_blocks(...))` |
| _exact_section | mask_fenced_code_blocks | 1275 | `mask_fenced_code_blocks(text)` |
| mask_fenced_code_blocks | content.splitlines | 138 | `content.splitlines(keepends=True)` |
| mask_fenced_code_blocks | _fence_marker | 139 | `_fence_marker(line)` |
| _fence_marker | line.lstrip | 255 | `line.lstrip(data not statically known)` |
| _fence_marker | stripped.startswith | 256 | `stripped.startswith('```')` |
| _fence_marker | len (src/llm_wiki_engine/wiki_media.py:_fence_marker) | 257 | `len(stripped)` |
| _fence_marker | len (src/llm_wiki_engine/wiki_media.py:_fence_marker) | 257 | `len(stripped.lstrip(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `masked.append` | `mask_fenced_code_blocks` | 141 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 152 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 154 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_exact_section` | `re.compile` | 1271 |
| external_call | `_exact_section` | `re.escape` | 1272 |
| unresolved_call | `_exact_section` | `pattern.search` | 1275 |
| unresolved_call | `mask_fenced_code_blocks` | `content.splitlines` | 138 |
| unresolved_call | `_fence_marker` | `line.lstrip` | 255 |
| unresolved_call | `_fence_marker` | `stripped.startswith` | 256 |
| step_limit | `exact_section_body` | `first 12 steps` | 0 |

## Behavior

This flow starts at `exact_section_body` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# is_generated_section

**Entry point:** `is_generated_section` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as is_generated_section
    participant p1 as _is_generated
    participant p2 as _markdown_lines
    participant p3 as title.casefold
    participant p4 as re.findall
    participant p5 as _GENERATED_STARTS.get
    participant p6 as normalize_markdown
    participant p7 as any
    participant p8 as _line_content
    participant p9 as _RELATIONSHIP_RE.match
    participant p10 as map
    participant p11 as text.replace(…).replace
    participant p12 as line.endswith
    participant p13 as text.replace
    p0->>p1: _is_generated
    p0->>p2: _markdown_lines
    p1-->>p3: title.casefold
    p2-->>p4: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p1-->>p5: _GENERATED_STARTS.get(title, (...))
    p2->>p6: normalize_markdown
    p1-->>p7: any(...)
    p2->>p8: _line_content
    p1-->>p9: _RELATIONSHIP_RE.match(line)
    p1-->>p10: map(_plain_line, lines)
    p6-->>p11: text.replace(…).replace('\r', '\n')
    p8-->>p12: line.endswith('\n')
    p6-->>p13: text.replace('\r\n', '\n')
```

> Call sequence diagram shows 13 of 13 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 3 (0 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 5, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 15, emitted: 15, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. is_generated_section"]
    s2["2. _is_generated"]
    s3["3. title.casefold"]
    s4["4. _GENERATED_STARTS.get"]
    s5["5. any"]
    s6["6. _RELATIONSHIP_RE.match"]
    s7["7. map"]
    s8["8. _markdown_lines"]
    s9["9. re.findall"]
    s10["10. normalize_markdown"]
    s11["11. text.replace(…).replace"]
    s12["12. text.replace"]
    s1 -->|"_is_generated(title, _markdown_lines(...))"| s2
    s2 -. "title.casefold(data not statically known)" .-> s3
    s2 -. "_GENERATED_STARTS.get(title, (...))" .-> s4
    s2 -. "any(...)" .-> s5
    s2 -. "_RELATIONSHIP_RE.match(line)" .-> s6
    s2 -. "map(_plain_line, lines)" .-> s7
    s1 -->|"_markdown_lines(body)"| s8
    s8 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s9
    s8 -->|"normalize_markdown(markdown)"| s10
    s10 -. "text.replace(…).replace('\r', '\n')" .-> s11
    s10 -. "text.replace('\r\n', '\n')" .-> s12
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s8 "../modules/markdown_sections.md"
    click s10 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `is_generated_section` | `title: str`, `body: str` | - | - | `_is_generated(...)` |
| `_is_generated` | `title: str`, `lines: Iterable[str]`, `start: str` | `_plain_line` | - | `any(...)` |
| `title.casefold` | - | - | - | - |
| `_GENERATED_STARTS.get` | - | - | - | - |
| `any` | - | - | - | - |
| `_RELATIONSHIP_RE.match` | - | - | - | - |
| `map` | - | - | - | - |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| is_generated_section | _is_generated | 761 | `_is_generated(title, _markdown_lines(...))` |
| _is_generated | title.casefold | 748 | `title.casefold(data not statically known)` |
| _is_generated | _GENERATED_STARTS.get | 749 | `_GENERATED_STARTS.get(title, (...))` |
| _is_generated | any | 750 | `any(...)` |
| _is_generated | _RELATIONSHIP_RE.match | 753 | `_RELATIONSHIP_RE.match(line)` |
| _is_generated | map | 754 | `map(_plain_line, lines)` |
| is_generated_section | _markdown_lines | 761 | `_markdown_lines(body)` |
| _markdown_lines | re.findall | 287 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |
| _markdown_lines | normalize_markdown | 287 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 151 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 151 | `text.replace('\r\n', '\n')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_is_generated` | `title.casefold` | 748 |
| unresolved_call | `_is_generated` | `_GENERATED_STARTS.get` | 749 |
| external_call | `_is_generated` | `any` | 750 |
| unresolved_call | `_is_generated` | `_RELATIONSHIP_RE.match` | 753 |
| external_call | `_is_generated` | `map` | 754 |
| external_call | `_markdown_lines` | `re.findall` | 287 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 151 |
| unresolved_call | `normalize_markdown` | `text.replace` | 151 |
| step_limit | `is_generated_section` | `first 12 steps` | 0 |

## Behavior

This flow starts at `is_generated_section` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

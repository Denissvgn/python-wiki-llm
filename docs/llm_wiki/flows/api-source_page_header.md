# source_page_header

**Entry point:** `source_page_header` (`api`)
**Source:** [section_ownership](../modules/section_ownership.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as source_page_header
    participant p1 as '\n'.join
    participant p2 as re.sub
    participant p3 as _divide_header
    participant p4 as normalize_markdown(…).split
    participant p5 as normalize_markdown
    participant p6 as written.append
    participant p7 as line.startswith
    participant p8 as line.rstrip
    participant p9 as _HEADER_LINE_RE.match
    participant p10 as (…).append
    participant p11 as text.replace(…).replace
    participant p12 as text.replace
    p0-->>p1: '\n'.join(...)
    p0-->>p2: re.sub('^(\\*\\*Location:\\*\\* `[^`]+:)[0-9]+`$', '\\g<1>0`', line)
    p0->>p3: _divide_header
    p3-->>p4: normalize_markdown(…).split('\n')
    p3->>p5: normalize_markdown
    p3-->>p6: written.append(line)
    p3-->>p7: line.startswith('```')
    p3-->>p6: written.append(line)
    p3-->>p8: line.rstrip('abcdefghijklmnopqrstuvwxyz')
    p3-->>p9: _HEADER_LINE_RE.match(line)
    p3-->>p7: line.startswith(' ')
    p3-->>p6: written.append(line)
    p3-->>p7: line.startswith(' ')
    p3-->>p10: (…).append(line)
    p5-->>p11: text.replace(…).replace('\r', '\n')
    p5-->>p12: text.replace('\r\n', '\n')
```

> Call sequence diagram shows 16 of 16 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 13 of 13 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 3, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 9, emitted: 9, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. source_page_header"]
    s2["2. '\n'.join"]
    s3["3. re.sub"]
    s4["4. _divide_header"]
    s5["5. normalize_markdown(…).split"]
    s6["6. normalize_markdown"]
    s7["7. text.replace(…).replace"]
    s8["8. text.replace"]
    s9["9. written.append"]
    s10["10. line.startswith"]
    s11["11. written.append"]
    s12["12. line.rstrip"]
    s1 -. "'\n'.join(...)" .-> s2
    s1 -. "re.sub('^(\\*\\*Location:\\*\\* #96;[^#96;]+:)[0-9]+#96;$', '\\g#60;1#62;0#96;', line)" .-> s3
    s1 -->|"_divide_header(text)"| s4
    s4 -. "normalize_markdown(…).split('\n')" .-> s5
    s4 -->|"normalize_markdown(text)"| s6
    s6 -. "text.replace(…).replace('\r', '\n')" .-> s7
    s6 -. "text.replace('\r\n', '\n')" .-> s8
    s4 -. "written.append(line)" .-> s9
    s4 -. "line.startswith('#96;#96;#96;')" .-> s10
    s4 -. "written.append(line)" .-> s11
    s4 -. "line.rstrip('abcdefghijklmnopqrstuvwxyz')" .-> s12
    b0["mutation written.append"]
    s4 -. "mutation written.append" .-> b0
    b1["mutation written.append"]
    s4 -. "mutation written.append" .-> b1
    b2["mutation written.append"]
    s4 -. "mutation written.append" .-> b2
    click s1 "../modules/section_ownership.md"
    click s4 "../modules/section_ownership.md"
    click s6 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `source_page_header` | `text: str` | - | - | `...` |
| `'\n'.join` | - | - | - | - |
| `re.sub` | - | - | - | - |
| `_divide_header` | `text: str` | - | - | `(...)` |
| `normalize_markdown(…).split` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `written.append` | - | - | - | - |
| `line.startswith` | - | - | - | - |
| `written.append` | - | - | - | - |
| `line.rstrip` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| source_page_header | '\n'.join | 1190 | `'\n'.join(...)` |
| source_page_header | re.sub | 1191 | `re.sub('^(\\*\\*Location:\\*\\* `[^`]+:)[0-9]+`$', '\\g<1>0`', line)` |
| source_page_header | _divide_header | 1192 | `_divide_header(text)` |
| _divide_header | normalize_markdown(…).split | 1169 | `normalize_markdown(text).split('\n')` |
| _divide_header | normalize_markdown | 1169 | `normalize_markdown(text)` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| _divide_header | written.append | 1171 | `written.append(line)` |
| _divide_header | line.startswith | 1173 | `line.startswith('```')` |
| _divide_header | written.append | 1174 | `written.append(line)` |
| _divide_header | line.rstrip | 1175 | `line.rstrip('abcdefghijklmnopqrstuvwxyz')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `written.append` | `_divide_header` | 1171 |
| mutation | `written.append` | `_divide_header` | 1174 |
| mutation | `written.append` | `_divide_header` | 1177 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `source_page_header` | `'\n'.join` | 1190 |
| external_call | `source_page_header` | `re.sub` | 1191 |
| unresolved_call | `_divide_header` | `normalize_markdown(text).split` | 1169 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `_divide_header` | `line.startswith` | 1173 |
| unresolved_call | `_divide_header` | `line.rstrip` | 1175 |
| step_limit | `source_page_header` | `first 12 steps` | 0 |

## Behavior

This flow starts at `source_page_header` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

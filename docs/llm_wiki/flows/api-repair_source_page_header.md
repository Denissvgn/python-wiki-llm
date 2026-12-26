# repair_source_page_header

**Entry point:** `repair_source_page_header` (`api`)
**Source:** [section_ownership](../modules/section_ownership.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as repair_source_page_header
    participant p1 as source_page_header
    participant p2 as _divide_header
    participant p3 as existing.rstrip().rpartition
    participant p4 as existing.rstrip
    participant p5 as (…).join(…).strip
    participant p6 as '\n'.join (src/llm_wiki_engine/secti…:repair_source_page_header)
    participant p7 as generated.replace
    participant p8 as '\n'.join (src/llm_wiki_engine/secti…ship.py:source_page_header)
    participant p9 as re.sub
    participant p10 as normalize_markdown(…).split
    participant p11 as normalize_markdown
    participant p12 as written.append
    participant p13 as line.startswith
    participant p14 as line.rstrip
    participant p15 as _HEADER_LINE_RE.match
    participant p16 as (…).append
    participant p17 as text.replace(…).replace
    participant p18 as text.replace
    p0->>p1: source_page_header
    p0->>p1: source_page_header
    p0->>p2: _divide_header
    p0-->>p3: existing.rstrip().rpartition('\n')
    p0-->>p4: existing.rstrip
    p0-->>p5: (…).join(…).strip
    p0-->>p6: '\n'.join (src/llm_wiki_engine/secti…:repair_source_page_header)(lines)
    p0-->>p7: generated.replace(heading, ...)
    p1-->>p8: '\n'.join (src/llm_wiki_engine/secti…ship.py:source_page_header)(...)
    p1-->>p9: re.sub('^(\\*\\*Location:\\*\\* `[^`]+:)[0-9]+`$', '\\g<1>0`', line)
    p1->>p2: _divide_header
    p2-->>p10: normalize_markdown(…).split('\n')
    p2->>p11: normalize_markdown
    p2-->>p12: written.append(line)
    p2-->>p13: line.startswith('```')
    p2-->>p12: written.append(line)
    p2-->>p14: line.rstrip('abcdefghijklmnopqrstuvwxyz')
    p2-->>p15: _HEADER_LINE_RE.match(line)
    p2-->>p13: line.startswith(' ')
    p2-->>p12: written.append(line)
    p2-->>p13: line.startswith(' ')
    p2-->>p16: (…).append(line)
    p11-->>p17: text.replace(…).replace('\r', '\n')
    p11-->>p18: text.replace('\r\n', '\n')
```

> Call sequence diagram shows 24 of 24 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 18 of 18 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 6, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 20, emitted: 20, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. repair_source_page_header"]
    s2["2. source_page_header"]
    s3["3. '\n'.join (src/llm_wiki_engine/secti…ship.py:source_page_header)"]
    s4["4. re.sub"]
    s5["5. _divide_header"]
    s6["6. normalize_markdown(…).split"]
    s7["7. normalize_markdown"]
    s8["8. text.replace(…).replace"]
    s9["9. text.replace"]
    s10["10. written.append"]
    s11["11. line.startswith"]
    s12["12. written.append"]
    s1 -->|"source_page_header(existing)"| s2
    s2 -. "'\n'.join (src/llm_wiki_engine/secti…ship.py:source_page_header)(...)" .-> s3
    s2 -. "re.sub('^(\\*\\*Location:\\*\\* #96;[^#96;]+:)[0-9]+#96;$', '\\g#60;1#62;0#96;', line)" .-> s4
    s2 -->|"_divide_header(text)"| s5
    s5 -. "normalize_markdown(…).split('\n')" .-> s6
    s5 -->|"normalize_markdown(text)"| s7
    s7 -. "text.replace(…).replace('\r', '\n')" .-> s8
    s7 -. "text.replace('\r\n', '\n')" .-> s9
    s5 -. "written.append(line)" .-> s10
    s5 -. "line.startswith('#96;#96;#96;')" .-> s11
    s5 -. "written.append(line)" .-> s12
    b0["mutation written.append"]
    s5 -. "mutation written.append" .-> b0
    b1["mutation written.append"]
    s5 -. "mutation written.append" .-> b1
    b2["mutation written.append"]
    s5 -. "mutation written.append" .-> b2
    click s1 "../modules/section_ownership.md"
    click s2 "../modules/section_ownership.md"
    click s5 "../modules/section_ownership.md"
    click s7 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `repair_source_page_header` | `existing: str`, `generated: str` | - | - | `existing`, `...` |
| `source_page_header` | `text: str` | - | - | `...` |
| `'\n'.join (src/llm_wiki_engine/secti…ship.py:source_page_header)` | - | - | - | - |
| `re.sub` | - | - | - | - |
| `_divide_header` | `text: str` | - | - | `(...)` |
| `normalize_markdown(…).split` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `written.append` | - | - | - | - |
| `line.startswith` | - | - | - | - |
| `written.append` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| repair_source_page_header | source_page_header | 1201 | `source_page_header(existing)` |
| source_page_header | '\n'.join (src/llm_wiki_engine/secti…ship.py:source_page_header) | 1190 | `'\n'.join(...)` |
| source_page_header | re.sub | 1191 | `re.sub('^(\\*\\*Location:\\*\\* `[^`]+:)[0-9]+`$', '\\g<1>0`', line)` |
| source_page_header | _divide_header | 1192 | `_divide_header(text)` |
| _divide_header | normalize_markdown(…).split | 1169 | `normalize_markdown(text).split('\n')` |
| _divide_header | normalize_markdown | 1169 | `normalize_markdown(text)` |
| normalize_markdown | text.replace(…).replace | 151 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 151 | `text.replace('\r\n', '\n')` |
| _divide_header | written.append | 1171 | `written.append(line)` |
| _divide_header | line.startswith | 1173 | `line.startswith('```')` |
| _divide_header | written.append | 1174 | `written.append(line)` |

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
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 151 |
| unresolved_call | `normalize_markdown` | `text.replace` | 151 |
| unresolved_call | `_divide_header` | `line.startswith` | 1173 |
| step_limit | `repair_source_page_header` | `first 12 steps` | 0 |

## Behavior

This flow starts at `repair_source_page_header` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

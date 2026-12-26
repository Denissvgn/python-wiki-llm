# close_open_block

**Entry point:** `close_open_block` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as close_open_block
    participant p1 as _scan_blocks
    participant p2 as _markdown_lines
    participant p3 as text.rstrip
    participant p4 as enumerate
    participant p5 as re.findall
    participant p6 as comments.append
    participant p7 as normalize_markdown
    participant p8 as _FENCE_OPEN_RE.fullmatch
    participant p9 as _line_content
    participant p10 as match.groups
    participant p11 as len
    participant p12 as info.strip
    participant p13 as _COMMENT_OPEN_RE.match
    participant p14 as text.replace(…).replace
    participant p15 as line.endswith
    participant p16 as text.replace
    p0->>p1: _scan_blocks
    p0->>p2: _markdown_lines
    p0-->>p3: text.rstrip('\n')
    p1-->>p4: enumerate(lines)
    p2-->>p5: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
    p1-->>p6: comments.append((...))
    p2->>p7: normalize_markdown
    p1-->>p8: _FENCE_OPEN_RE.fullmatch(line)
    p2->>p9: _line_content
    p1-->>p10: match.groups
    p1-->>p11: len(run)
    p1-->>p11: len(opened)
    p1-->>p12: info.strip
    p1-->>p13: _COMMENT_OPEN_RE.match(line)
    p7-->>p14: text.replace(…).replace('\r', '\n')
    p9-->>p15: line.endswith('\n')
    p7-->>p16: text.replace('\r\n', '\n')
```

> Call sequence diagram shows 17 of 17 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 9 of 9 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 5, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 12, emitted: 12, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. close_open_block"]
    s2["2. _scan_blocks"]
    s3["3. enumerate"]
    s4["4. comments.append"]
    s5["5. _FENCE_OPEN_RE.fullmatch"]
    s6["6. match.groups"]
    s7["7. len"]
    s8["8. len"]
    s9["9. info.strip"]
    s10["10. _COMMENT_OPEN_RE.match"]
    s11["11. _markdown_lines"]
    s12["12. re.findall"]
    s1 -->|"_scan_blocks(_markdown_lines(...))"| s2
    s2 -. "enumerate(lines)" .-> s3
    s2 -. "comments.append((...))" .-> s4
    s2 -. "_FENCE_OPEN_RE.fullmatch(line)" .-> s5
    s2 -. "match.groups(data not statically known)" .-> s6
    s2 -. "len(run)" .-> s7
    s2 -. "len(opened)" .-> s8
    s2 -. "info.strip(data not statically known)" .-> s9
    s2 -. "_COMMENT_OPEN_RE.match(line)" .-> s10
    s1 -->|"_markdown_lines(text)"| s11
    s11 -. "re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))" .-> s12
    b0["mutation comments.append"]
    s2 -. "mutation comments.append" .-> b0
    click s1 "../modules/markdown_sections.md"
    click s2 "../modules/markdown_sections.md"
    click s11 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `close_open_block` | `text: str` | - | - | `...` |
| `_scan_blocks` | `lines: Iterable[str]` | - | - | `(...)` |
| `enumerate` | - | - | - | - |
| `comments.append` | - | - | - | - |
| `_FENCE_OPEN_RE.fullmatch` | - | - | - | - |
| `match.groups` | - | - | - | - |
| `len` | - | - | - | - |
| `len` | - | - | - | - |
| `info.strip` | - | - | - | - |
| `_COMMENT_OPEN_RE.match` | - | - | - | - |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |
| `re.findall` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| close_open_block | _scan_blocks | 887 | `_scan_blocks(_markdown_lines(...))` |
| _scan_blocks | enumerate | 861 | `enumerate(lines)` |
| _scan_blocks | comments.append | 864 | `comments.append((...))` |
| _scan_blocks | _FENCE_OPEN_RE.fullmatch | 867 | `_FENCE_OPEN_RE.fullmatch(line)` |
| _scan_blocks | match.groups | 869 | `match.groups(data not statically known)` |
| _scan_blocks | len | 873 | `len(run)` |
| _scan_blocks | len | 873 | `len(opened)` |
| _scan_blocks | info.strip | 873 | `info.strip(data not statically known)` |
| _scan_blocks | _COMMENT_OPEN_RE.match | 875 | `_COMMENT_OPEN_RE.match(line)` |
| close_open_block | _markdown_lines | 887 | `_markdown_lines(text)` |
| _markdown_lines | re.findall | 287 | `re.findall('[^\\n]*\\n\|[^\\n]+$', normalize_markdown(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `comments.append` | `_scan_blocks` | 864 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_scan_blocks` | `enumerate` | 861 |
| unresolved_call | `_scan_blocks` | `_FENCE_OPEN_RE.fullmatch` | 867 |
| unresolved_call | `_scan_blocks` | `match.groups` | 869 |
| unresolved_call | `_scan_blocks` | `info.strip` | 873 |
| unresolved_call | `_scan_blocks` | `_COMMENT_OPEN_RE.match` | 875 |
| external_call | `_markdown_lines` | `re.findall` | 287 |
| step_limit | `close_open_block` | `first 12 steps` | 0 |

## Behavior

This flow starts at `close_open_block` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

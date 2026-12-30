# page_declaration

**Entry point:** `page_declaration` (`api`)
**Source:** [described_pages](../modules/described_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [io](../modules/io.md), [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as page_declaration
    participant p1 as described_declaration
    participant p2 as page_text
    participant p3 as page_scope
    participant p4 as without_notice
    participant p5 as normalize_markdown
    participant p6 as path.startswith
    participant p7 as line.strip
    participant p8 as decode_markdown_bytes
    participant p9 as text.partition(…)[…].split
    participant p10 as text.partition
    participant p11 as data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)
    participant p12 as line[…].strip
    participant p13 as line.startswith
    participant p14 as pattern.fullmatch
    participant p15 as len
    participant p16 as titles[…].endswith
    participant p17 as text.removeprefix
    participant p18 as text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)
    participant p19 as data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    participant p20 as text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)
    participant p21 as MarkdownEncodingError
    participant p22 as text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    participant p23 as text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    p0->>p1: described_declaration
    p0->>p2: page_text
    p0->>p3: page_scope
    p1->>p4: without_notice
    p2->>p5: normalize_markdown
    p3-->>p6: path.startswith('entities/')
    p1-->>p7: line.strip
    p2->>p8: decode_markdown_bytes
    p1-->>p9: text.partition(…)[…].split('\n')
    p2->>p5: normalize_markdown
    p1-->>p10: text.partition('\n ')
    p2-->>p11: data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)('utf-8', 'replace')
    p1-->>p7: line.strip
    p1-->>p12: line[…].strip
    p1-->>p13: line.startswith(' ')
    p1-->>p14: pattern.fullmatch(line)
    p1-->>p15: len(paths)
    p1-->>p16: titles[…].endswith(' Module')
    p4-->>p17: text.removeprefix(mark)
    p5-->>p18: text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r', '\n')
    p8-->>p19: data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('utf-8')
    p5-->>p20: text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r\n', '\n')
    p8-->>p19: data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('cp1252')
    p8->>p21: MarkdownEncodingError
    p8-->>p22: text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r', '\n')
    p8-->>p23: text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r\n', '\n')
```

> Call sequence diagram shows 26 of 26 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 17 of 17 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 8, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 25, emitted: 25, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `page_declaration` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `described_declaration` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `without_notice` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `text.removeprefix` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.partition(…)[…].split` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line[…].strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `pattern.fullmatch` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. page_declaration"]
    s2["2. described_declaration"]
    s3["3. without_notice"]
    s4["4. text.removeprefix"]
    s5["5. line.strip"]
    s6["6. text.partition(…)[…].split"]
    s7["7. text.partition"]
    s8["8. line.strip"]
    s9["9. line[…].strip"]
    s10["10. line.startswith"]
    s11["11. pattern.fullmatch"]
    s12["12. len"]
    s1 -->|"described_declaration(page_text(...), page_scope(...))"| s2
    s2 -->|"without_notice(text)"| s3
    s3 -. "text.removeprefix(mark)" .-> s4
    s2 -. "line.strip(data not statically known)" .-> s5
    s2 -. "text.partition(…)[…].split('\n')" .-> s6
    s2 -. "text.partition('\n#35;#35; ')" .-> s7
    s2 -. "line.strip(data not statically known)" .-> s8
    s2 -. "line[…].strip(data not statically known)" .-> s9
    s2 -. "line.startswith('#35; ')" .-> s10
    s2 -. "pattern.fullmatch(line)" .-> s11
    s2 -. "len(paths)" .-> s12
    click s1 "../modules/described_pages.md"
    click s2 "../modules/described_pages.md"
    click s3 "../modules/described_pages.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `page_declaration` | `path: str`, `data: bytes` | - | - | `described_declaration(...)` |
| `described_declaration` | `text: str`, `scope: str` | `_LOCATION`, `_PATH` | - | `None`, `...`, `(...)` |
| `without_notice` | `text: str` | `FORMER` | - | `text` |
| `text.removeprefix` | - | - | - | - |
| `line.strip` | - | - | - | - |
| `text.partition(…)[…].split` | - | - | - | - |
| `text.partition` | - | - | - | - |
| `line.strip` | - | - | - | - |
| `line[…].strip` | - | - | - | - |
| `line.startswith` | - | - | - | - |
| `pattern.fullmatch` | - | - | - | - |
| `len` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| page_declaration | described_declaration | 54 | `described_declaration(page_text(...), page_scope(...))` |
| described_declaration | without_notice | 41 | `without_notice(text)` |
| without_notice | text.removeprefix | 35 | `text.removeprefix(mark)` |
| described_declaration | line.strip | 42 | `line.strip(data not statically known)` |
| described_declaration | text.partition(…)[…].split | 42 | `text.partition('\n## ')[0].split('\n')` |
| described_declaration | text.partition | 42 | `text.partition('\n## ')` |
| described_declaration | line.strip | 42 | `line.strip(data not statically known)` |
| described_declaration | line[…].strip | 43 | `line[2:].strip(data not statically known)` |
| described_declaration | line.startswith | 43 | `line.startswith('# ')` |
| described_declaration | pattern.fullmatch | 45 | `pattern.fullmatch(line)` |
| described_declaration | len | 46 | `len(paths)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `without_notice` | `text.removeprefix` | 35 |
| unresolved_call | `described_declaration` | `line.strip` | 42 |
| unresolved_call | `described_declaration` | `text.partition('\n## ')[0].split` | 42 |
| unresolved_call | `described_declaration` | `text.partition` | 42 |
| unresolved_call | `described_declaration` | `line[2:].strip` | 43 |
| unresolved_call | `described_declaration` | `line.startswith` | 43 |
| unresolved_call | `described_declaration` | `pattern.fullmatch` | 45 |
| step_limit | `page_declaration` | `first 12 steps` | 0 |

## Behavior

This flow starts at `page_declaration` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

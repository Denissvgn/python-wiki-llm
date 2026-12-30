# page_text

**Entry point:** `page_text` (`api`)
**Source:** [described_pages](../modules/described_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [io](../modules/io.md), [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as page_text
    participant p1 as normalize_markdown
    participant p2 as decode_markdown_bytes
    participant p3 as data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)
    participant p4 as text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)
    participant p5 as data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    participant p6 as text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)
    participant p7 as MarkdownEncodingError
    participant p8 as text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    participant p9 as text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    p0->>p1: normalize_markdown
    p0->>p2: decode_markdown_bytes
    p0->>p1: normalize_markdown
    p0-->>p3: data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)('utf-8', 'replace')
    p1-->>p4: text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r', '\n')
    p2-->>p5: data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('utf-8')
    p1-->>p6: text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r\n', '\n')
    p2-->>p5: data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('cp1252')
    p2->>p7: MarkdownEncodingError
    p2-->>p8: text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r', '\n')
    p2-->>p9: text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r\n', '\n')
```

> Call sequence diagram shows 11 of 11 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 7 of 7 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 4, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 10, emitted: 10, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `page_text` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `normalize_markdown` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `decode_markdown_bytes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `MarkdownEncodingError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `normalize_markdown` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. page_text"]
    s2["2. normalize_markdown"]
    s3["3. text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)"]
    s4["4. text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)"]
    s5["5. decode_markdown_bytes"]
    s6["6. data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s7["7. data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s8["8. MarkdownEncodingError"]
    s9["9. text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s10["10. text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s11["11. normalize_markdown"]
    s12["12. data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)"]
    s1 -->|"normalize_markdown(decode_markdown_bytes(...))"| s2
    s2 -. "text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r', '\n')" .-> s3
    s2 -. "text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r\n', '\n')" .-> s4
    s1 -->|"decode_markdown_bytes(data)"| s5
    s5 -. "data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('utf-8')" .-> s6
    s5 -. "data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('cp1252')" .-> s7
    s5 -->|"MarkdownEncodingError(page, exc)"| s8
    s5 -. "text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r', '\n')" .-> s9
    s5 -. "text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r\n', '\n')" .-> s10
    s1 -->|"normalize_markdown(data.decode(...))"| s11
    s1 -. "data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)('utf-8', 'replace')" .-> s12
    click s1 "../modules/described_pages.md"
    click s2 "../modules/markdown_sections.md"
    click s5 "../modules/io.md"
    click s8 "../modules/io.md"
    click s11 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `page_text` | `data: bytes` | - | - | `normalize_markdown(...)`, `normalize_markdown(...)` |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)` | - | - | - | - |
| `text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)` | - | - | - | - |
| `decode_markdown_bytes` | `data: bytes`, `page: str \| None` | - | - | `...` |
| `data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | - | - | - | - |
| `data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | - | - | - | - |
| `MarkdownEncodingError` | - | - | - | - |
| `text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | - | - | - | - |
| `text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)` | - | - | - | - |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| page_text | normalize_markdown | 28 | `normalize_markdown(decode_markdown_bytes(...))` |
| normalize_markdown | text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown) | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown) | 150 | `text.replace('\r\n', '\n')` |
| page_text | decode_markdown_bytes | 28 | `decode_markdown_bytes(data)` |
| decode_markdown_bytes | data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 173 | `data.decode('utf-8')` |
| decode_markdown_bytes | data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 176 | `data.decode('cp1252')` |
| decode_markdown_bytes | MarkdownEncodingError | 178 | `MarkdownEncodingError(page, exc)` |
| decode_markdown_bytes | text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 179 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| decode_markdown_bytes | text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 179 | `text.replace('\r\n', '\n')` |
| page_text | normalize_markdown | 30 | `normalize_markdown(data.decode(...))` |
| page_text | data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text) | 30 | `data.decode('utf-8', 'replace')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| unresolved_call | `decode_markdown_bytes` | `data.decode` | 173 |
| unresolved_call | `decode_markdown_bytes` | `data.decode` | 176 |
| unresolved_call | `decode_markdown_bytes` | `text.replace('\r\n', '\n').replace` | 179 |
| unresolved_call | `decode_markdown_bytes` | `text.replace` | 179 |
| unresolved_call | `page_text` | `data.decode` | 30 |

## Behavior

This flow starts at `page_text` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

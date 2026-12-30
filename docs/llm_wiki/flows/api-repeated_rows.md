# repeated_rows

**Entry point:** `repeated_rows` (`api`)
**Source:** [described_pages](../modules/described_pages.md)
**Modules touched:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [described_pages](../modules/described_pages.md), [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as repeated_rows
    participant p1 as shown_semantics
    participant p2 as shown_docstring
    participant p3 as _shown_cells
    participant p4 as _sanitize_source_doc_markdown
    participant p5 as _source_doc_first_line
    participant p6 as close_open_block
    participant p7 as _markdown_lines
    participant p8 as _table_text
    participant p9 as normalize_markdown
    participant p10 as _scan_blocks
    participant p11 as _line_content
    participant p12 as isinstance
    participant p13 as semantics.get
    participant p14 as row.get
    participant p15 as recorded.items
    participant p16 as texts.items
    participant p17 as str(…).replace(…).replace
    participant p18 as _OPEN_LINK_RE.search
    participant p19 as str(…).replace
    participant p20 as str (src/llm_wiki_cli/services…rap_runtime.py:_table_text)
    participant p21 as text.replace(…).replace
    participant p22 as _sanitize_source_doc_markdown(…).split
    participant p23 as text.replace
    participant p24 as _SOURCE_DOC_LINK_RE.sub
    participant p25 as str (src/llm_wiki_cli/services…nitize_source_doc_markdown)
    participant p26 as text.rstrip
    participant p27 as enumerate
    participant p28 as re.findall
    p0->>p1: shown_semantics
    p1->>p2: shown_docstring
    p1->>p3: _shown_cells
    p2->>p4: _sanitize_source_doc_markdown
    p3->>p5: _source_doc_first_line
    p4->>p6: close_open_block
    p6->>p7: _markdown_lines
    p1->>p8: _table_text
    p2->>p9: normalize_markdown
    p6->>p10: _scan_blocks
    p7->>p11: _line_content
    p1-->>p12: isinstance(texts, str)
    p0-->>p13: semantics.get('repeated_rows', (...))
    p0-->>p14: row.get('entity')
    p0-->>p14: row.get('occurrence')
    p1-->>p15: recorded.items
    p1-->>p12: isinstance(texts, Mapping)
    p1-->>p16: texts.items
    p8-->>p17: str(…).replace(…).replace('|', '\\|')
    p3-->>p18: _OPEN_LINK_RE.search(line)
    p8-->>p19: str(…).replace('\n', '<br>')
    p8-->>p20: str (src/llm_wiki_cli/services…rap_runtime.py:_table_text)(value)
    p9-->>p21: text.replace(…).replace('\r', '\n')
    p5-->>p22: _sanitize_source_doc_markdown(…).split('\n')
    p9-->>p23: text.replace('\r\n', '\n')
    p4-->>p24: _SOURCE_DOC_LINK_RE.sub(repl, str(...))
    p4-->>p25: str (src/llm_wiki_cli/services…nitize_source_doc_markdown)(value)
    p6-->>p26: text.rstrip('\n')
    p10-->>p27: enumerate(lines)
    p7-->>p28: re.findall('[^\\n]*\\n|[^\\n]+$', normalize_markdown(...))
```

> Call sequence diagram shows 30 of 40 interactions; 10 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 8 (2 omitted); unresolved 13 of 18 (5 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 14 | - | unresolved | 5 |
| `src/llm_wiki_engine/markdown_sections.py:_scan_blocks` | 14 | - | external | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 23 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 1 |
| `src/llm_wiki_cli/services/bootstrap_runtime.py:_shown_cells` | 35 | [src/llm_wiki_cli/services/bootstrap_runtime.py](../modules/bootstrap_runtime.md) | internal | 1 |
| `src/llm_wiki_cli/services/bootstrap_runtime.py:_source_doc_first_line` | 38 | [src/llm_wiki_cli/services/bootstrap_runtime.py](../modules/bootstrap_runtime.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 15, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 41, emitted: 41, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. repeated_rows"]
    s2["2. semantics.get"]
    s3["3. row.get"]
    s4["4. row.get"]
    s5["5. shown_semantics"]
    s6["6. recorded.items"]
    s7["7. isinstance"]
    s8["8. shown_docstring"]
    s9["9. normalize_markdown"]
    s10["10. text.replace(…).replace"]
    s11["11. text.replace"]
    s12["12. _sanitize_source_doc_markdown"]
    s1 -. "semantics.get('repeated_rows', (...))" .-> s2
    s1 -. "row.get('entity')" .-> s3
    s1 -. "row.get('occurrence')" .-> s4
    s1 -->|"shown_semantics({...})"| s5
    s5 -. "recorded.items(data not statically known)" .-> s6
    s5 -. "isinstance(texts, str)" .-> s7
    s5 -->|"shown_docstring(texts)"| s8
    s8 -->|"normalize_markdown(_sanitize_source_doc_markdown(...))"| s9
    s9 -. "text.replace(…).replace('\r', '\n')" .-> s10
    s9 -. "text.replace('\r\n', '\n')" .-> s11
    s8 -->|"_sanitize_source_doc_markdown(value)"| s12
    click s1 "../modules/described_pages.md"
    click s5 "../modules/bootstrap_runtime.md"
    click s8 "../modules/bootstrap_runtime.md"
    click s9 "../modules/markdown_sections.md"
    click s12 "../modules/bootstrap_runtime.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `repeated_rows` | `semantics: Mapping`, `entity: str \| None`, `occurrence: int \| None` | - | - | - |
| `semantics.get` | - | - | - | - |
| `row.get` | - | - | - | - |
| `row.get` | - | - | - | - |
| `shown_semantics` | `recorded: Mapping \| None` | `Mapping` | `shown[...]`, `shown[...]` | `None`, `shown` |
| `recorded.items` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `shown_docstring` | `value: object` | - | - | `...` |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_sanitize_source_doc_markdown` | `value: object` | - | - | `''`, `close_open_block(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| repeated_rows | semantics.get | 81 | `semantics.get('repeated_rows', (...))` |
| repeated_rows | row.get | 82 | `row.get('entity')` |
| repeated_rows | row.get | 82 | `row.get('occurrence')` |
| repeated_rows | shown_semantics | 84 | `shown_semantics({...})` |
| shown_semantics | recorded.items | 292 | `recorded.items(data not statically known)` |
| shown_semantics | isinstance | 293 | `isinstance(texts, str)` |
| shown_semantics | shown_docstring | 294 | `shown_docstring(texts)` |
| shown_docstring | normalize_markdown | 270 | `normalize_markdown(_sanitize_source_doc_markdown(...))` |
| normalize_markdown | text.replace(…).replace | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 150 | `text.replace('\r\n', '\n')` |
| shown_docstring | _sanitize_source_doc_markdown | 270 | `_sanitize_source_doc_markdown(value)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `repeated_rows` | `semantics.get` | 81 |
| unresolved_call | `repeated_rows` | `row.get` | 82 |
| unresolved_call | `shown_semantics` | `recorded.items` | 292 |
| external_call | `shown_semantics` | `isinstance` | 293 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 150 |
| unresolved_call | `normalize_markdown` | `text.replace` | 150 |
| step_limit | `repeated_rows` | `first 12 steps` | 0 |
| truncated_flow | `repeated_rows` | `depth limit` | 0 |

## Behavior

This flow starts at `repeated_rows` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

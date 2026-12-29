# is_in_conflict

**Entry point:** `is_in_conflict` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [io](../modules/io.md), [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md), and 2 more

**Complete modules touched:**

- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_merge](../modules/wiki_merge.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as is_in_conflict
    participant p1 as page_text
    participant p2 as has_open_conflict
    participant p3 as has_stray_mark
    participant p4 as versions
    participant p5 as decode_markdown_bytes
    participant p6 as mask_fenced_code_blocks
    participant p7 as normalize_markdown
    participant p8 as _divided
    participant p9 as _fence_marker
    participant p10 as MarkdownEncodingError
    participant p11 as _mask_line
    participant p12 as Versions
    participant p13 as any (src/llm_wiki_cli/services…licts.py:has_open_conflict)
    participant p14 as data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)
    participant p15 as any (src/llm_wiki_cli/services…onflicts.py:has_stray_mark)
    participant p16 as re.fullmatch
    participant p17 as line.rstrip (src/llm_wiki_cli/services…onflicts.py:has_stray_mark)
    participant p18 as text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)
    participant p19 as data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    participant p20 as text.splitlines
    participant p21 as content.splitlines
    participant p22 as text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)
    participant p23 as line.rstrip(…).partition
    participant p24 as marks.count
    participant p25 as line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    participant p26 as masked.append
    participant p27 as text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)
    participant p28 as len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    p0->>p1: page_text
    p0->>p2: has_open_conflict
    p0->>p3: has_stray_mark
    p3->>p4: versions
    p1->>p5: decode_markdown_bytes
    p2->>p6: mask_fenced_code_blocks
    p1->>p7: normalize_markdown
    p2->>p8: _divided
    p6->>p9: _fence_marker
    p5->>p10: MarkdownEncodingError
    p6->>p11: _mask_line
    p4->>p12: Versions
    p2-->>p13: any (src/llm_wiki_cli/services…licts.py:has_open_conflict)(...)
    p1-->>p14: data.decode (src/llm_wiki_cli/services…scribed_pages.py:page_text)('utf-8', 'replace')
    p3-->>p15: any (src/llm_wiki_cli/services…onflicts.py:has_stray_mark)(...)
    p3-->>p16: re.fullmatch('<{7} .+|\\|{7} .+|>{7} .+', line.rstrip(...))
    p3-->>p17: line.rstrip (src/llm_wiki_cli/services…onflicts.py:has_stray_mark)
    p7-->>p18: text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r', '\n')
    p5-->>p19: data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('utf-8')
    p8-->>p20: text.splitlines(keepends=True)
    p6-->>p21: content.splitlines(keepends=True)
    p7-->>p22: text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r\n', '\n')
    p5-->>p19: data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('cp1252')
    p8-->>p23: line.rstrip(…).partition(' ')
    p4-->>p24: marks.count(_OURS)
    p8-->>p25: line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)('\r\n')
    p6-->>p26: masked.append(_mask_line(...))
    p4-->>p24: marks.count(_END)
    p5-->>p27: text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r', '\n')
    p8-->>p28: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(set(...))
```

> Call sequence diagram shows 30 of 57 interactions; 27 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 14 (10 omitted); unresolved 14 of 26 (12 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/io.py:decode_markdown_bytes` | 6 | - | unresolved | 1 |
| `src/llm_wiki_cli/services/described_pages.py:page_text` | 2 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 1 |
| `src/llm_wiki_cli/services/merge_conflicts.py:_divided` | 16 | - | external | 3 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 26 | - | unresolved | 5 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 26 | - | external | 4 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 37 | - | unresolved | 2 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 37 | - | external | 3 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 24 | - | unresolved | 3 |
> Omission summary shows 8 of 13 groups; 5 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 18; effect analysis evaluated: 16, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 16 source steps with known totals: observed: 60, emitted: 60, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `is_in_conflict` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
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

```mermaid
flowchart LR
    s1["1. is_in_conflict"]
    s2["2. page_text"]
    s3["3. normalize_markdown"]
    s4["4. text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)"]
    s5["5. text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)"]
    s6["6. decode_markdown_bytes"]
    s7["7. data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s8["8. data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s9["9. MarkdownEncodingError"]
    s10["10. text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s11["11. text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)"]
    s12["12. normalize_markdown"]
    s1 -->|"page_text(data)"| s2
    s2 -->|"normalize_markdown(decode_markdown_bytes(...))"| s3
    s3 -. "text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r', '\n')" .-> s4
    s3 -. "text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown)('\r\n', '\n')" .-> s5
    s2 -->|"decode_markdown_bytes(data)"| s6
    s6 -. "data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('utf-8')" .-> s7
    s6 -. "data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes)('cp1252')" .-> s8
    s6 -->|"MarkdownEncodingError(page, exc)"| s9
    s6 -. "text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r', '\n')" .-> s10
    s6 -. "text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes)('\r\n', '\n')" .-> s11
    s2 -->|"normalize_markdown(data.decode(...))"| s12
    click s1 "../modules/wiki_merge.md"
    click s2 "../modules/described_pages.md"
    click s3 "../modules/markdown_sections.md"
    click s6 "../modules/io.md"
    click s9 "../modules/io.md"
    click s12 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `is_in_conflict` | `data: bytes`, `everywhere: bool` | - | - | `False`, `...` |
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

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| is_in_conflict | page_text | 710 | `page_text(data)` |
| page_text | normalize_markdown | 27 | `normalize_markdown(decode_markdown_bytes(...))` |
| normalize_markdown | text.replace(…).replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown) | 150 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace (src/llm_wiki_engine/markd…ions.py:normalize_markdown) | 150 | `text.replace('\r\n', '\n')` |
| page_text | decode_markdown_bytes | 27 | `decode_markdown_bytes(data)` |
| decode_markdown_bytes | data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 173 | `data.decode('utf-8')` |
| decode_markdown_bytes | data.decode (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 176 | `data.decode('cp1252')` |
| decode_markdown_bytes | MarkdownEncodingError | 178 | `MarkdownEncodingError(page, exc)` |
| decode_markdown_bytes | text.replace(…).replace (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 179 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| decode_markdown_bytes | text.replace (src/llm_wiki_engine/io.py:decode_markdown_bytes) | 179 | `text.replace('\r\n', '\n')` |
| page_text | normalize_markdown | 29 | `normalize_markdown(data.decode(...))` |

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
| step_limit | `is_in_conflict` | `first 12 steps` | 0 |

## Behavior

This flow starts at `is_in_conflict` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# merge_entity_semantics

**Entry point:** `merge_entity_semantics` (`api`)
**Source:** [section_ownership](../modules/section_ownership.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [knowledge_evidence](../modules/knowledge_evidence.md), [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as merge_entity_semantics
    participant p1 as _merge_page
    participant p2 as _tables
    participant p3 as describe_new_page
    participant p4 as describe_page
    participant p5 as _merge_description
    participant p6 as _same_text
    participant p7 as preserve_table_description_cells
    participant p8 as table_description_cells
    participant p9 as _retain_unmarked_overload_guidance
    participant p10 as parse_markdown_document
    participant p11 as _markdown_lines
    participant p12 as section_bounds
    participant p13 as _generated_bounds
    participant p14 as _description_table
    participant p15 as _headings
    participant p16 as _shown_docstring
    participant p17 as _text_lines
    participant p18 as _describe
    participant p19 as description_parts
    participant p20 as _block_lines
    participant p21 as _level_two_bounds
    participant p22 as _iter_structural_headings
    participant p23 as _part_texts
    participant p24 as hash_json
    participant p25 as close_open_block
    participant p26 as _frontmatter_extent
    participant p27 as compact_bytes
    participant p28 as _texts
    participant p29 as next (src/llm_wiki_engine/secti…_ownership.py:_merge_page)
    participant p30 as semantics.get (src/llm_wiki_engine/secti…py:merge_entity_semantics)
    p0->>p1: _merge_page
    p0->>p2: _tables
    p1->>p3: describe_new_page
    p1->>p4: describe_page
    p1->>p5: _merge_description
    p1->>p6: _same_text
    p1->>p7: preserve_table_description_cells
    p1->>p8: table_description_cells
    p1->>p9: _retain_unmarked_overload_guidance
    p9->>p10: parse_markdown_document
    p3->>p11: _markdown_lines
    p7->>p12: section_bounds
    p8->>p13: _generated_bounds
    p8->>p14: _description_table
    p3->>p15: _headings
    p3->>p16: _shown_docstring
    p5->>p17: _text_lines
    p3->>p18: _describe
    p4->>p19: description_parts
    p15->>p20: _block_lines
    p12->>p21: _level_two_bounds
    p10->>p22: _iter_structural_headings
    p18->>p23: _part_texts
    p10->>p24: hash_json
    p23->>p25: close_open_block
    p22->>p26: _frontmatter_extent
    p24->>p27: compact_bytes
    p1->>p28: _texts
    p1-->>p29: next (src/llm_wiki_engine/secti…_ownership.py:_merge_page)(iter(...), None)
    p0-->>p30: semantics.get (src/llm_wiki_engine/secti…py:merge_entity_semantics)('description')
```

> Call sequence diagram shows 30 of 351 interactions; 321 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 119 (118 omitted); unresolved 1 of 125 (124 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/section_ownership.py:_texts` | 3 | - | external | 4 |
| `src/llm_wiki_engine/markdown_sections.py:describe_new_page` | 8 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 3 |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 9 | - | unresolved | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 12 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_markdown_lines` | 12 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:_line_content` | 15 | - | unresolved | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_description_line` | 17 | - | external | 1 |
| `src/llm_wiki_engine/markdown_sections.py:_description_line` | 17 | - | unresolved | 1 |
> Omission summary shows 8 of 98 groups; 90 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 108; effect analysis evaluated: 101, partial: 0, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 101 source steps with known totals: observed: 386, emitted: 386, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `merge_entity_semantics` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_merge_page` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `_texts` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `isinstance (src/llm_wiki_engine/section_ownership.py:_texts)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_engine/section_ownership.py:_texts)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `tuple (src/llm_wiki_engine/section_ownership.py:_texts)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_engine/section_ownership.py:_texts)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `describe_new_page` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `normalize_markdown` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `text.replace(…).replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_markdown_lines` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. merge_entity_semantics"]
    s2["2. _merge_page"]
    s3["3. _texts"]
    s4["4. isinstance (src/llm_wiki_engine/section_ownership.py:_texts)"]
    s5["5. isinstance (src/llm_wiki_engine/section_ownership.py:_texts)"]
    s6["6. tuple (src/llm_wiki_engine/section_ownership.py:_texts)"]
    s7["7. isinstance (src/llm_wiki_engine/section_ownership.py:_texts)"]
    s8["8. describe_new_page"]
    s9["9. normalize_markdown"]
    s10["10. text.replace(…).replace"]
    s11["11. text.replace"]
    s12["12. _markdown_lines"]
    s1 -->|"_merge_page(existing, generated, (...), semantics.get(...), _tables(...), description)"| s2
    s2 -->|"_texts(old_description)"| s3
    s3 -. "isinstance (src/llm_wiki_engine/section_ownership.py:_texts)(value, str)" .-> s4
    s3 -. "isinstance (src/llm_wiki_engine/section_ownership.py:_texts)(value, tuple)" .-> s5
    s3 -. "tuple (src/llm_wiki_engine/section_ownership.py:_texts)(...)" .-> s6
    s3 -. "isinstance (src/llm_wiki_engine/section_ownership.py:_texts)(text, str)" .-> s7
    s2 -->|"describe_new_page(generated, docstring)"| s8
    s8 -->|"normalize_markdown(markdown)"| s9
    s9 -. "text.replace(…).replace('\r', '\n')" .-> s10
    s9 -. "text.replace('\r\n', '\n')" .-> s11
    s8 -->|"_markdown_lines(text)"| s12
    click s1 "../modules/section_ownership.md"
    click s2 "../modules/section_ownership.md"
    click s3 "../modules/section_ownership.md"
    click s8 "../modules/markdown_sections.md"
    click s9 "../modules/markdown_sections.md"
    click s12 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `merge_entity_semantics` | `existing: str`, `generated: str`, `old_semantics: Mapping[str, object] \| None`, `description: str \| None` | - | - | `_merge_page(...)` |
| `_merge_page` | `existing: str`, `generated: str`, `table_headings: tuple[str, ...]`, `old_description: object`, `old_tables: Mapping[str, Mapping[str, str \| tuple[str, ...]]]`, `docstring: str \| None`, `overloads: bool` | - | - | `SemanticMergeResult(...)` |
| `_texts` | `value: object` | - | - | `tuple(...)` |
| `isinstance (src/llm_wiki_engine/section_ownership.py:_texts)` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/section_ownership.py:_texts)` | - | - | - | - |
| `tuple (src/llm_wiki_engine/section_ownership.py:_texts)` | - | - | - | - |
| `isinstance (src/llm_wiki_engine/section_ownership.py:_texts)` | - | - | - | - |
| `describe_new_page` | `markdown: str`, `docstring: str \| None` | - | - | `None`, `_describe(...)` |
| `normalize_markdown` | `text: str` | - | - | `...` |
| `text.replace(…).replace` | - | - | - | - |
| `text.replace` | - | - | - | - |
| `_markdown_lines` | `markdown: str`, `keepends: bool` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| merge_entity_semantics | _merge_page | 1358 | `_merge_page(existing, generated, (...), semantics.get(...), _tables(...), description)` |
| _merge_page | _texts | 1292 | `_texts(old_description)` |
| _texts | isinstance (src/llm_wiki_engine/section_ownership.py:_texts) | 1256 | `isinstance(value, str)` |
| _texts | isinstance (src/llm_wiki_engine/section_ownership.py:_texts) | 1256 | `isinstance(value, tuple)` |
| _texts | tuple (src/llm_wiki_engine/section_ownership.py:_texts) | 1257 | `tuple(...)` |
| _texts | isinstance (src/llm_wiki_engine/section_ownership.py:_texts) | 1257 | `isinstance(text, str)` |
| _merge_page | describe_new_page | 1293 | `describe_new_page(generated, docstring)` |
| describe_new_page | normalize_markdown | 1116 | `normalize_markdown(markdown)` |
| normalize_markdown | text.replace(…).replace | 151 | `text.replace('\r\n', '\n').replace('\r', '\n')` |
| normalize_markdown | text.replace | 151 | `text.replace('\r\n', '\n')` |
| describe_new_page | _markdown_lines | 1117 | `_markdown_lines(text)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_texts` | `isinstance` | 1256 |
| external_call | `_texts` | `isinstance` | 1257 |
| unresolved_call | `normalize_markdown` | `text.replace('\r\n', '\n').replace` | 151 |
| unresolved_call | `normalize_markdown` | `text.replace` | 151 |
| step_limit | `merge_entity_semantics` | `first 12 steps` | 0 |
| truncated_flow | `merge_entity_semantics` | `depth limit` | 0 |

## Behavior

This flow starts at `merge_entity_semantics` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

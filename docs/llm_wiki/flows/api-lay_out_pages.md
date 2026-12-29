# lay_out_pages

**Entry point:** `lay_out_pages` (`api`)
**Source:** [merged_pages](../modules/merged_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [io](../modules/io.md), [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md), and 4 more

**Complete modules touched:**

- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [validation](../modules/validation.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_media](../modules/wiki_media.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as lay_out_pages
    participant p1 as _Placement.run
    participant p2 as _Placement
    participant p3 as _Placement._is_left_out
    participant p4 as page_declaration
    participant p5 as _Placement._holder
    participant p6 as _Placement._settle
    participant p7 as _Placement._has_page_of_person
    participant p8 as _Placement._find_leftovers
    participant p9 as _Placement._lay_aside
    participant p10 as described_declaration
    participant p11 as page_text
    participant p12 as has_open_conflict
    participant p13 as _free_name
    participant p14 as is_same_text
    participant p15 as _Placement._name_missing_texts
    participant p16 as _Placement._is_elsewhere
    participant p17 as _Placement._choose
    participant p18 as _Placement._is_needed
    participant p19 as _Placement._place_on_history_page
    participant p20 as _Placement._follow_links
    participant p21 as decode_markdown_bytes
    participant p22 as mask_fenced_code_blocks
    participant p23 as portable_path_key
    participant p24 as _Placement._miss
    participant p25 as _Placement._is_settled
    participant p26 as Dropped
    participant p27 as Origin
    participant p28 as _Placement.content
    participant p29 as sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)
    participant p30 as path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)
    p0->>p1: _Placement.run
    p0->>p2: _Placement
    p1->>p3: _Placement._is_left_out
    p1->>p4: page_declaration
    p1->>p5: _Placement._holder
    p1->>p6: _Placement._settle
    p1->>p7: _Placement._has_page_of_person
    p1->>p8: _Placement._find_leftovers
    p1->>p9: _Placement._lay_aside
    p4->>p10: described_declaration
    p4->>p11: page_text
    p8->>p12: has_open_conflict
    p9->>p13: _free_name
    p6->>p14: is_same_text
    p6->>p15: _Placement._name_missing_texts
    p9->>p16: _Placement._is_elsewhere
    p6->>p17: _Placement._choose
    p9->>p18: _Placement._is_needed
    p9->>p19: _Placement._place_on_history_page
    p9->>p20: _Placement._follow_links
    p11->>p21: decode_markdown_bytes
    p12->>p22: mask_fenced_code_blocks
    p1->>p23: portable_path_key
    p1->>p24: _Placement._miss
    p1->>p25: _Placement._is_settled
    p1->>p26: Dropped
    p1->>p27: Origin
    p6->>p28: _Placement.content
    p1-->>p29: sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(..., key=...)
    p1-->>p30: path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(FOLDERS)
```

> Call sequence diagram shows 30 of 336 interactions; 306 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 66 (65 omitted); unresolved 1 of 164 (163 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/validation.py:portable_path_key` | 5 | - | unresolved | 1 |
| `src/llm_wiki_engine/validation.py:portable_path_key` | 5 | - | external | 1 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement.run` | 2 | - | unresolved | 23 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._is_left_out` | 9 | - | unresolved | 2 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._is_left_out` | 9 | - | external | 1 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._is_left_out` | 9 | [src/llm_wiki_cli/services/merged_pages.py](../modules/merged_pages.md) | internal | 1 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._counts` | 12 | - | unresolved | 3 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._counts` | 12 | - | external | 1 |
> Omission summary shows 8 of 89 groups; 81 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 107; effect analysis evaluated: 100, partial: 3, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 103 source steps with known totals: observed: 450, emitted: 433, omitted: 17. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `lay_out_pages` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_Placement.run` | `available` | `partial` | `available` | `31` | `19` | `12` |
| `sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `portable_path_key` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `unicodedata.normalize(…).casefold` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `unicodedata.normalize` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.commits.file (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_Placement._is_left_out` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `self.source.is_selected (src/llm_wiki_cli/services…y:_Placement._is_left_out)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (src/llm_wiki_cli/services…y:_Placement._is_left_out)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_Placement._counts` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. lay_out_pages"]
    s2["2. _Placement.run"]
    s3["3. sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)"]
    s4["4. path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)"]
    s5["5. portable_path_key"]
    s6["6. unicodedata.normalize(…).casefold"]
    s7["7. unicodedata.normalize"]
    s8["8. self.commits.file (src/llm_wiki_cli/services…d_pages.py:_Placement.run)"]
    s9["9. _Placement._is_left_out"]
    s10["10. self.source.is_selected (src/llm_wiki_cli/services…y:_Placement._is_left_out)"]
    s11["11. any (src/llm_wiki_cli/services…y:_Placement._is_left_out)"]
    s12["12. _Placement._counts"]
    s1 -->|"_Placement.run(data not statically known)"| s2
    s2 -. "sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(..., key=...)" .-> s3
    s2 -. "path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(FOLDERS)" .-> s4
    s2 -->|"portable_path_key(path)"| s5
    s5 -. "unicodedata.normalize(…).casefold(data not statically known)" .-> s6
    s5 -. "unicodedata.normalize('NFC', value)" .-> s7
    s2 -. "self.commits.file (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(path)" .-> s8
    s2 -->|"_Placement._is_left_out(path, page_declaration(...))"| s9
    s9 -. "self.source.is_selected (src/llm_wiki_cli/services…y:_Placement._is_left_out)(found)" .-> s10
    s9 -. "any (src/llm_wiki_cli/services…y:_Placement._is_left_out)(...)" .-> s11
    s9 -->|"_Placement._counts(version, page)"| s12
    b0["mutation self.crowded.add"]
    s2 -. "mutation self.crowded.add" .-> b0
    b1["mutation self.missing.pop"]
    s2 -. "mutation self.missing.pop" .-> b1
    b2["mutation self.result.removed.add"]
    s2 -. "mutation self.result.removed.add" .-> b2
    click s1 "../modules/merged_pages.md"
    click s2 "../modules/merged_pages.md"
    click s5 "../modules/validation.md"
    click s9 "../modules/merged_pages.md"
    click s12 "../modules/merged_pages.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `lay_out_pages` | `sides: Sides`, `source: Source`, `layout: Layout` | - | - | - |
| `_Placement.run` | - | `self.sides.all`, `FOLDERS`, `self.sides.kept.tree`, `self.source.selection`, `self.sides.all`, `self.leaving`, `self.sides.all`, `WHOLE_PAGE` | `self.leaving`, `self.moved[...]`, `self.result.of_persons[...]`, `self.places[...]`, `self.strays[...]`, `self.result.leaving`, `self.result.chosen[...]`, `self.result.origins[...]` | - |
| `sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | - | - | - | - |
| `path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | - | - | - | - |
| `portable_path_key` | `value: str` | - | - | `...` |
| `unicodedata.normalize(…).casefold` | - | - | - | - |
| `unicodedata.normalize` | - | - | - | - |
| `self.commits.file (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | - | - | - | - |
| `_Placement._is_left_out` | `path: str`, `found: Declaration \| None` | - | - | `False`, `...` |
| `self.source.is_selected (src/llm_wiki_cli/services…y:_Placement._is_left_out)` | - | - | - | - |
| `any (src/llm_wiki_cli/services…y:_Placement._is_left_out)` | - | - | - | - |
| `_Placement._counts` | `version: Version`, `page: Page` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| lay_out_pages | _Placement.run | 511 | `_Placement(sides, source, layout).run(data not statically known)` |
| _Placement.run | sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run) | 535 | `sorted(..., key=...)` |
| _Placement.run | path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run) | 535 | `path.startswith(FOLDERS)` |
| _Placement.run | portable_path_key | 536 | `portable_path_key(path)` |
| portable_path_key | unicodedata.normalize(…).casefold | 466 | `unicodedata.normalize('NFC', value).casefold(data not statically known)` |
| portable_path_key | unicodedata.normalize | 466 | `unicodedata.normalize('NFC', value)` |
| _Placement.run | self.commits.file (src/llm_wiki_cli/services…d_pages.py:_Placement.run) | 539 | `self.commits.file(path)` |
| _Placement.run | _Placement._is_left_out | 539 | `self._is_left_out(path, page_declaration(...))` |
| _Placement._is_left_out | self.source.is_selected (src/llm_wiki_cli/services…y:_Placement._is_left_out) | 701 | `self.source.is_selected(found)` |
| _Placement._is_left_out | any (src/llm_wiki_cli/services…y:_Placement._is_left_out) | 703 | `any(...)` |
| _Placement._is_left_out | _Placement._counts | 703 | `self._counts(version, page)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `self.crowded.add` | `_Placement.run` | 542 |
| mutation | `self.missing.pop` | `_Placement.run` | 555 |
| mutation | `self.result.removed.add` | `_Placement.run` | 566 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_Placement.run` | `sorted` | 535 |
| unresolved_call | `_Placement.run` | `path.startswith` | 535 |
| unresolved_call | `portable_path_key` | `unicodedata.normalize('NFC', value).casefold` | 466 |
| external_call | `portable_path_key` | `unicodedata.normalize` | 466 |
| unresolved_call | `_Placement.run` | `self.commits.file` | 539 |
| unresolved_call | `_Placement._is_left_out` | `self.source.is_selected` | 701 |
| external_call | `_Placement._is_left_out` | `any` | 703 |
| step_limit | `lay_out_pages` | `first 12 steps` | 0 |

## Behavior

This flow starts at `lay_out_pages` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

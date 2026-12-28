# lay_out_pages

**Entry point:** `lay_out_pages` (`api`)
**Source:** [merged_pages](../modules/merged_pages.md)
**Modules touched:** [described_pages](../modules/described_pages.md), [io](../modules/io.md), [markdown_sections](../modules/markdown_sections.md), [merged_pages](../modules/merged_pages.md), and 2 more

**Complete modules touched:**

- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [merged_pages](../modules/merged_pages.md)
- [validation](../modules/validation.md)
- [wiki_commits](../modules/wiki_commits.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as lay_out_pages
    participant p1 as _Placement.run
    participant p2 as _Placement
    participant p3 as _Placement._settle
    participant p4 as _Placement._lay_aside
    participant p5 as page_declaration
    participant p6 as is_same_text
    participant p7 as _Placement._is_elsewhere
    participant p8 as _Placement._is_needed
    participant p9 as _Placement._place_on_history_page
    participant p10 as _Placement._choose
    participant p11 as _Placement._follow_links
    participant p12 as described_declaration
    participant p13 as _Placement._definitions
    participant p14 as page_text
    participant p15 as _Placement._is_gone
    participant p16 as decode_markdown_bytes
    participant p17 as _Placement._is_settled
    participant p18 as Origin
    participant p19 as _Placement.content
    participant p20 as portable_path_key
    participant p21 as _Placement._miss
    participant p22 as _Placement._best
    participant p23 as Dropped
    participant p24 as _with_plain_line_ends
    participant p25 as page_scope
    participant p26 as without_notice
    participant p27 as normalize_markdown
    participant p28 as _definitions
    participant p29 as sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)
    participant p30 as path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)
    p0->>p1: _Placement.run
    p0->>p2: _Placement
    p1->>p3: _Placement._settle
    p1->>p4: _Placement._lay_aside
    p3->>p5: page_declaration
    p3->>p6: is_same_text
    p4->>p7: _Placement._is_elsewhere
    p4->>p8: _Placement._is_needed
    p4->>p9: _Placement._place_on_history_page
    p3->>p10: _Placement._choose
    p4->>p11: _Placement._follow_links
    p5->>p12: described_declaration
    p8->>p13: _Placement._definitions
    p5->>p14: page_text
    p8->>p15: _Placement._is_gone
    p14->>p16: decode_markdown_bytes
    p1->>p17: _Placement._is_settled
    p1->>p18: Origin
    p3->>p19: _Placement.content
    p4->>p20: portable_path_key
    p3->>p21: _Placement._miss
    p3->>p22: _Placement._best
    p3->>p23: Dropped
    p6->>p24: _with_plain_line_ends
    p5->>p25: page_scope
    p12->>p26: without_notice
    p14->>p27: normalize_markdown
    p13->>p28: _definitions
    p1-->>p29: sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(...)
    p1-->>p30: path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(FOLDERS)
```

> Call sequence diagram shows 30 of 203 interactions; 173 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 43 (42 omitted); unresolved 1 of 100 (99 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._is_settled` | 5 | - | unresolved | 5 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._is_settled` | 5 | - | external | 8 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement.content` | 20 | - | unresolved | 2 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._settle` | 19 | - | unresolved | 14 |
| `src/llm_wiki_cli/services/merged_pages.py:_Placement._settle` | 19 | - | external | 7 |
| `src/llm_wiki_cli/services/described_pages.py:without_notice` | 29 | - | unresolved | 1 |
| `src/llm_wiki_cli/services/described_pages.py:described_declaration` | 28 | - | unresolved | 8 |
| `src/llm_wiki_cli/services/described_pages.py:described_declaration` | 28 | - | external | 1 |
> Omission summary shows 8 of 50 groups; 42 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 61; effect analysis evaluated: 57, partial: 1, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 58 source steps with known totals: observed: 221, emitted: 220, omitted: 1. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `lay_out_pages` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_Placement.run` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_Placement._is_settled` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `side.tree.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `tree.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…py:_Placement._is_settled)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…py:_Placement._is_settled)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.commits.has_version` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `next (src/llm_wiki_cli/services…py:_Placement._is_settled)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `iter (src/llm_wiki_cli/services…py:_Placement._is_settled)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. lay_out_pages"]
    s2["2. _Placement.run"]
    s3["3. sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)"]
    s4["4. path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)"]
    s5["5. _Placement._is_settled"]
    s6["6. side.tree.get"]
    s7["7. tree.get"]
    s8["8. len (src/llm_wiki_cli/services…py:_Placement._is_settled)"]
    s9["9. len (src/llm_wiki_cli/services…py:_Placement._is_settled)"]
    s10["10. self.commits.has_version"]
    s11["11. next (src/llm_wiki_cli/services…py:_Placement._is_settled)"]
    s12["12. iter (src/llm_wiki_cli/services…py:_Placement._is_settled)"]
    s1 -->|"_Placement.run(data not statically known)"| s2
    s2 -. "sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(...)" .-> s3
    s2 -. "path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)(FOLDERS)" .-> s4
    s2 -->|"_Placement._is_settled(path)"| s5
    s5 -. "side.tree.get(path)" .-> s6
    s5 -. "tree.get(path)" .-> s7
    s5 -. "len (src/llm_wiki_cli/services…py:_Placement._is_settled)(blobs)" .-> s8
    s5 -. "len (src/llm_wiki_cli/services…py:_Placement._is_settled)(changed)" .-> s9
    s5 -. "self.commits.has_version(path, next(...))" .-> s10
    s5 -. "next (src/llm_wiki_cli/services…py:_Placement._is_settled)(iter(...))" .-> s11
    s5 -. "iter (src/llm_wiki_cli/services…py:_Placement._is_settled)(...)" .-> s12
    click s1 "../modules/merged_pages.md"
    click s2 "../modules/merged_pages.md"
    click s5 "../modules/merged_pages.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `lay_out_pages` | `sides: Sides`, `source_root: Path`, `layout: Layout` | - | - | - |
| `_Placement.run` | - | `self.sides.all`, `FOLDERS`, `self.missing`, `self.sides.all`, `self.chosen`, `self.sides.all`, `self.sides.all` | `self.result.chosen[...]`, `self.result.origins[...]` | - |
| `sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | - | - | - | - |
| `path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run)` | - | - | - | - |
| `_Placement._is_settled` | `path: str` | `self.sides.all`, `self.sides.all`, `self.given`, `self.sides.all` | - | `False`, `True`, `...` |
| `side.tree.get` | - | - | - | - |
| `tree.get` | - | - | - | - |
| `len (src/llm_wiki_cli/services…py:_Placement._is_settled)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…py:_Placement._is_settled)` | - | - | - | - |
| `self.commits.has_version` | - | - | - | - |
| `next (src/llm_wiki_cli/services…py:_Placement._is_settled)` | - | - | - | - |
| `iter (src/llm_wiki_cli/services…py:_Placement._is_settled)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| lay_out_pages | _Placement.run | 414 | `_Placement(sides, source_root, layout).run(data not statically known)` |
| _Placement.run | sorted (src/llm_wiki_cli/services…d_pages.py:_Placement.run) | 439 | `sorted(...)` |
| _Placement.run | path.startswith (src/llm_wiki_cli/services…d_pages.py:_Placement.run) | 439 | `path.startswith(FOLDERS)` |
| _Placement.run | _Placement._is_settled | 441 | `self._is_settled(path)` |
| _Placement._is_settled | side.tree.get | 460 | `side.tree.get(path)` |
| _Placement._is_settled | tree.get | 461 | `tree.get(path)` |
| _Placement._is_settled | len (src/llm_wiki_cli/services…py:_Placement._is_settled) | 463 | `len(blobs)` |
| _Placement._is_settled | len (src/llm_wiki_cli/services…py:_Placement._is_settled) | 463 | `len(changed)` |
| _Placement._is_settled | self.commits.has_version | 463 | `self.commits.has_version(path, next(...))` |
| _Placement._is_settled | next (src/llm_wiki_cli/services…py:_Placement._is_settled) | 463 | `next(iter(...))` |
| _Placement._is_settled | iter (src/llm_wiki_cli/services…py:_Placement._is_settled) | 463 | `iter(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_Placement.run` | `sorted` | 439 |
| unresolved_call | `_Placement.run` | `path.startswith` | 439 |
| unresolved_call | `_Placement._is_settled` | `side.tree.get` | 460 |
| unresolved_call | `_Placement._is_settled` | `tree.get` | 461 |
| unresolved_call | `_Placement._is_settled` | `self.commits.has_version` | 463 |
| external_call | `_Placement._is_settled` | `next` | 463 |
| external_call | `_Placement._is_settled` | `iter` | 463 |
| step_limit | `lay_out_pages` | `first 12 steps` | 0 |

## Behavior

This flow starts at `lay_out_pages` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

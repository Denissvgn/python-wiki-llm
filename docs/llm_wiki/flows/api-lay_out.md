# lay_out

**Entry point:** `lay_out` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [concept_identity](../modules/concept_identity.md), [described_pages](../modules/described_pages.md), [io](../modules/io.md), [knowledge_governance](../modules/knowledge_governance.md), and 9 more

**Complete modules touched:**

- [concept_identity](../modules/concept_identity.md)
- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_model](../modules/knowledge_model.md)
- [markdown_sections](../modules/markdown_sections.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [validation](../modules/validation.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_merge](../modules/wiki_merge.md)
- [workflow_migration](../modules/workflow_migration.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as lay_out
    participant p1 as _take_surfaces
    participant p2 as _lay_out_files
    participant p3 as _lay_out_other_files
    participant p4 as _lay_out_ledger
    participant p5 as lay_out_pages
    participant p6 as _name_unreadable_pages
    participant p7 as _name_lost_edits
    participant p8 as Layout
    participant p9 as Sides
    participant p10 as _Placement.run
    participant p11 as is_same_text
    participant p12 as _is_in_wiki
    participant p13 as page_text
    participant p14 as combine_ledgers
    participant p15 as combine_section
    participant p16 as own_texts
    participant p17 as _is_neutral
    participant p18 as _merged_file
    participant p19 as _with_texts
    participant p20 as has_neutral_generated_behavior
    participant p21 as decode_markdown_bytes
    participant p22 as exact_section_body
    participant p23 as has_text
    participant p24 as GovernanceLedger.from_payload
    participant p25 as _Placement._settle
    participant p26 as description_parts
    participant p27 as _Placement._lay_aside
    participant p28 as _Choice.result
    participant p29 as sorted (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)
    participant p30 as commits.files
    p0->>p1: _take_surfaces
    p0->>p2: _lay_out_files
    p0->>p3: _lay_out_other_files
    p0->>p4: _lay_out_ledger
    p0->>p5: lay_out_pages
    p0->>p6: _name_unreadable_pages
    p0->>p7: _name_lost_edits
    p0->>p8: Layout
    p0->>p9: Sides
    p5->>p10: _Placement.run
    p4->>p11: is_same_text
    p2->>p12: _is_in_wiki
    p1->>p13: page_text
    p4->>p14: combine_ledgers
    p1->>p15: combine_section
    p6->>p16: own_texts
    p1->>p17: _is_neutral
    p2->>p18: _merged_file
    p2->>p19: _with_texts
    p17->>p20: has_neutral_generated_behavior
    p13->>p21: decode_markdown_bytes
    p15->>p22: exact_section_body
    p12->>p23: has_text
    p14->>p24: GovernanceLedger.from_payload
    p10->>p25: _Placement._settle
    p16->>p26: description_parts
    p10->>p27: _Placement._lay_aside
    p15->>p28: _Choice.result
    p1-->>p29: sorted (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)(...)
    p3-->>p30: commits.files(side.commit)
```

> Call sequence diagram shows 30 of 792 interactions; 762 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 140 (139 omitted); unresolved 1 of 348 (347 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/wiki_merge.py:_take_surfaces` | 4 | - | unresolved | 7 |
| `src/llm_wiki_cli/services/wiki_merge.py:_take_surfaces` | 4 | - | external | 2 |
| `src/llm_wiki_cli/services/described_pages.py:page_text` | 14 | [src/llm_wiki_engine/markdown_sections.py](../modules/markdown_sections.md) | internal | 2 |
| `src/llm_wiki_engine/markdown_sections.py:normalize_markdown` | 15 | - | unresolved | 2 |
| `src/llm_wiki_engine/io.py:decode_markdown_bytes` | 18 | - | unresolved | 4 |
| `src/llm_wiki_engine/io.py:decode_markdown_bytes` | 18 | [src/llm_wiki_engine/io.py](../modules/io.md) | internal | 1 |
| `src/llm_wiki_cli/services/described_pages.py:page_text` | 14 | - | unresolved | 1 |
| `src/llm_wiki_cli/services/merge_conflicts.py:combine_section` | 27 | [src/llm_wiki_cli/services/merge_conflicts.py](../modules/merge_conflicts.md) | internal | 2 |
> Omission summary shows 8 of 204 groups; 196 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 305; effect analysis evaluated: 242, partial: 4, unavailable: 59. Counts include steps omitted from the displayed trace.

Collector observations for 246 source steps with known totals: observed: 1102, emitted: 1090, omitted: 12. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `lay_out` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `Layout` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `Sides` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `_take_surfaces` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `sorted (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).glob (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commits.file (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `side.tree.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `name.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commits.is_stored_as` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. lay_out"]
    s2["2. Layout"]
    s3["3. Sides"]
    s4["4. _take_surfaces"]
    s5["5. sorted (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)"]
    s6["6. (…).glob (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)"]
    s7["7. commits.file (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)"]
    s8["8. len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)"]
    s9["9. len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)"]
    s10["10. side.tree.items"]
    s11["11. name.startswith"]
    s12["12. commits.is_stored_as"]
    s1 -->|"Layout(data not statically known)"| s2
    s1 -->|"Sides(commits, commits.branches, commits.merges)"| s3
    s1 -->|"_take_surfaces(sides, layout)"| s4
    s4 -. "sorted (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)(...)" .-> s5
    s4 -. "(…).glob (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)('*.md')" .-> s6
    s4 -. "commits.file (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)(path)" .-> s7
    s4 -. "len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)(owners)" .-> s8
    s4 -. "len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)(sides.all)" .-> s9
    s4 -. "side.tree.items(data not statically known)" .-> s10
    s4 -. "name.startswith(...)" .-> s11
    s4 -. "commits.is_stored_as(data, taken)" .-> s12
    click s1 "../modules/wiki_merge.md"
    click s2 "../modules/merged_pages.md"
    click s3 "../modules/merged_pages.md"
    click s4 "../modules/wiki_merge.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `lay_out` | `commits: WikiCommits`, `source_root: Path` | - | - | `layout` |
| `Layout` | - | - | - | - |
| `Sides` | `commits: WikiCommits`, `branches: Iterable[Branch]`, `merges: Iterable[Merge]` | `self.all`, `self.all`, `self.merges`, `self.all`, `self.decided` | `self.commits`, `self.merges`, `self.all`, `self._pages`, `self._earlier`, `self.kept`, `self.decided` | - |
| `_take_surfaces` | `sides: Sides`, `layout: Layout` | `PageKind` | `layout.contents[...]` | - |
| `sorted (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | - | - | - | - |
| `(…).glob (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | - | - | - | - |
| `commits.file (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces)` | - | - | - | - |
| `side.tree.items` | - | - | - | - |
| `name.startswith` | - | - | - | - |
| `commits.is_stored_as` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| lay_out | Layout | 157 | `Layout(data not statically known)` |
| lay_out | Sides | 159 | `Sides(commits, commits.branches, commits.merges)` |
| lay_out | _take_surfaces | 160 | `_take_surfaces(sides, layout)` |
| _take_surfaces | sorted (src/llm_wiki_cli/services…i_merge.py:_take_surfaces) | 382 | `sorted(...)` |
| _take_surfaces | (…).glob (src/llm_wiki_cli/services…i_merge.py:_take_surfaces) | 382 | `(commits.root / kind.value).glob('*.md')` |
| _take_surfaces | commits.file (src/llm_wiki_cli/services…i_merge.py:_take_surfaces) | 385 | `commits.file(path)` |
| _take_surfaces | len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces) | 386 | `len(owners)` |
| _take_surfaces | len (src/llm_wiki_cli/services…i_merge.py:_take_surfaces) | 386 | `len(sides.all)` |
| _take_surfaces | side.tree.items | 388 | `side.tree.items(data not statically known)` |
| _take_surfaces | name.startswith | 388 | `name.startswith(...)` |
| _take_surfaces | commits.is_stored_as | 389 | `commits.is_stored_as(data, taken)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_take_surfaces` | `sorted` | 382 |
| unresolved_call | `_take_surfaces` | `(commits.root / kind.value).glob` | 382 |
| unresolved_call | `_take_surfaces` | `commits.file` | 385 |
| unresolved_call | `_take_surfaces` | `side.tree.items` | 388 |
| unresolved_call | `_take_surfaces` | `name.startswith` | 388 |
| unresolved_call | `_take_surfaces` | `commits.is_stored_as` | 389 |
| step_limit | `lay_out` | `first 12 steps` | 0 |
| truncated_flow | `lay_out` | `depth limit` | 0 |

## Behavior

This flow starts at `lay_out` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

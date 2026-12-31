# lay_out

**Entry point:** `lay_out` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [concept_identity](../modules/concept_identity.md), [described_pages](../modules/described_pages.md), [io](../modules/io.md), and 15 more

**Complete modules touched:**

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [concept_identity](../modules/concept_identity.md)
- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_model](../modules/knowledge_model.md)
- [markdown_sections](../modules/markdown_sections.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [path_policy](../modules/path_policy.md)
- [source_retirement](../modules/source_retirement.md)
- [source_selection](../modules/source_selection.md)
- [validation](../modules/validation.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_merge](../modules/wiki_merge.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as lay_out
    participant p1 as resolve_source_selection
    participant p2 as _take_surfaces
    participant p3 as _lay_out_files
    participant p4 as _lay_out_other_files
    participant p5 as _lay_out_ledger
    participant p6 as lay_out_pages
    participant p7 as _name_unreadable_pages
    participant p8 as _name_lost_edits
    participant p9 as MergedSurfaces.find
    participant p10 as Layout
    participant p11 as Source
    participant p12 as Sides
    participant p13 as MergedSurfaces
    participant p14 as _Placement.run
    participant p15 as MergedSurfaces._separate_texts
    participant p16 as _override_text
    participant p17 as _locate_exact_path
    participant p18 as is_same_text
    participant p19 as _read_config
    participant p20 as _policy_from_content
    participant p21 as _generated_before
    participant p22 as _validate_policy_filesystem
    participant p23 as combine_ledgers
    participant p24 as own_texts
    participant p25 as MergedSurfaces._source
    participant p26 as MergedSurfaces._bring_texts
    participant p27 as page_text
    participant p28 as _own_texts
    participant p29 as set (src/llm_wiki_cli/services/wiki_merge.py:lay_out)
    participant p30 as layout.origins.keys
    p0->>p1: resolve_source_selection
    p0->>p2: _take_surfaces
    p0->>p3: _lay_out_files
    p0->>p4: _lay_out_other_files
    p0->>p5: _lay_out_ledger
    p0->>p6: lay_out_pages
    p0->>p7: _name_unreadable_pages
    p0->>p8: _name_lost_edits
    p0->>p9: MergedSurfaces.find
    p0->>p10: Layout
    p0->>p11: Source
    p0->>p12: Sides
    p0->>p13: MergedSurfaces
    p6->>p14: _Placement.run
    p9->>p15: MergedSurfaces._separate_texts
    p1->>p16: _override_text
    p1->>p17: _locate_exact_path
    p5->>p18: is_same_text
    p1->>p19: _read_config
    p1->>p20: _policy_from_content
    p8->>p21: _generated_before
    p1->>p22: _validate_policy_filesystem
    p5->>p23: combine_ledgers
    p7->>p24: own_texts
    p9->>p25: MergedSurfaces._source
    p9->>p26: MergedSurfaces._bring_texts
    p2->>p27: page_text
    p2->>p28: _own_texts
    p0-->>p29: set (src/llm_wiki_cli/services/wiki_merge.py:lay_out)
    p0-->>p30: layout.origins.keys
```

> Call sequence diagram shows 30 of 1356 interactions; 1326 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 265 (264 omitted); unresolved 1 of 557 (556 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/source_selection.py:resolve_source_selection` | 4 | - | unresolved | 2 |
| `src/llm_wiki_engine/source_selection.py:resolve_source_selection` | 4 | - | external | 1 |
| `src/llm_wiki_engine/source_selection.py:resolve_source_selection` | 4 | [src/llm_wiki_engine/source_selection.py](../modules/source_selection.md) | internal | 3 |
| `src/llm_wiki_engine/source_selection.py:_override_text` | 8 | - | external | 3 |
| `src/llm_wiki_engine/source_selection.py:_override_text` | 8 | - | unresolved | 1 |
| `src/llm_wiki_engine/source_selection.py:_override_text` | 8 | [src/llm_wiki_engine/source_selection.py](../modules/source_selection.md) | internal | 3 |
| `src/llm_wiki_engine/source_selection.py:_selection_path` | 15 | [src/llm_wiki_engine/source_selection.py](../modules/source_selection.md) | internal | 4 |
| `src/llm_wiki_engine/source_selection.py:_require_selection_path` | 16 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 1 |
> Omission summary shows 8 of 374 groups; 366 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 535; effect analysis evaluated: 415, partial: 11, unavailable: 109. Counts include steps omitted from the displayed trace.

Collector observations for 426 source steps with known totals: observed: 1995, emitted: 1944, omitted: 51. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `lay_out` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `Layout` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `Source` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `resolve_source_selection` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `Path(…).resolve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (src/llm_wiki_engine/sourc…:resolve_source_selection)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SourceSelectionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_override_text` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (src/llm_wiki_engine/sourc…lection.py:_override_text)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `override.as_posix` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.fspath` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SourceSelectionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. lay_out"]
    s2["2. Layout"]
    s3["3. Source"]
    s4["4. resolve_source_selection"]
    s5["5. Path(…).resolve"]
    s6["6. Path (src/llm_wiki_engine/sourc…:resolve_source_selection)"]
    s7["7. SourceSelectionError"]
    s8["8. _override_text"]
    s9["9. isinstance (src/llm_wiki_engine/sourc…lection.py:_override_text)"]
    s10["10. override.as_posix"]
    s11["11. os.fspath"]
    s12["12. SourceSelectionError"]
    s1 -->|"Layout(data not statically known)"| s2
    s1 -->|"Source(source_root, resolve_source_selection(...))"| s3
    s1 -->|"resolve_source_selection(source_root, source_selection)"| s4
    s4 -. "Path(…).resolve(data not statically known)" .-> s5
    s4 -. "Path (src/llm_wiki_engine/sourc…:resolve_source_selection)(root)" .-> s6
    s4 -->|"SourceSelectionError('source_root', 'must resolve to a repository path')"| s7
    s4 -->|"_override_text(override)"| s8
    s8 -. "isinstance (src/llm_wiki_engine/sourc…lection.py:_override_text)(override, Path)" .-> s9
    s8 -. "override.as_posix(data not statically known)" .-> s10
    s8 -. "os.fspath(override)" .-> s11
    s8 -->|"SourceSelectionError('source_selection', 'override must be a repository-relative path')"| s12
    click s1 "../modules/wiki_merge.md"
    click s2 "../modules/merged_pages.md"
    click s3 "../modules/merged_pages.md"
    click s4 "../modules/source_selection.md"
    click s7 "../modules/source_selection.md"
    click s8 "../modules/source_selection.md"
    click s12 "../modules/source_selection.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `lay_out` | `commits: WikiCommits`, `source_root: Path`, `source_selection: str \| Path \| None` | - | `layout.source`, `layout.contents`, `layout.renamed`, `layout.removed` | `layout` |
| `Layout` | - | - | - | - |
| `Source` | `root: Path`, `selection: SourceSelectionPolicy \| None` | - | `self.root`, `self.selection`, `self._defined` | - |
| `resolve_source_selection` | `root: str \| Path`, `override: str \| Path \| None` | `SOURCE_SELECTION_PATH` | - | `None`, `None`, `policy` |
| `Path(…).resolve` | - | - | - | - |
| `Path (src/llm_wiki_engine/sourc…:resolve_source_selection)` | - | - | - | - |
| `SourceSelectionError` | - | - | - | - |
| `_override_text` | `override: str \| Path` | `Path` | - | `_selection_path(...)` |
| `isinstance (src/llm_wiki_engine/sourc…lection.py:_override_text)` | - | - | - | - |
| `override.as_posix` | - | - | - | - |
| `os.fspath` | - | - | - | - |
| `SourceSelectionError` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| lay_out | Layout | 191 | `Layout(data not statically known)` |
| lay_out | Source | 193 | `Source(source_root, resolve_source_selection(...))` |
| lay_out | resolve_source_selection | 193 | `resolve_source_selection(source_root, source_selection)` |
| resolve_source_selection | Path(…).resolve | 606 | `Path(root).resolve(data not statically known)` |
| resolve_source_selection | Path (src/llm_wiki_engine/sourc…:resolve_source_selection) | 606 | `Path(root)` |
| resolve_source_selection | SourceSelectionError | 608 | `SourceSelectionError('source_root', 'must resolve to a repository path')` |
| resolve_source_selection | _override_text | 615 | `_override_text(override)` |
| _override_text | isinstance (src/llm_wiki_engine/sourc…lection.py:_override_text) | 583 | `isinstance(override, Path)` |
| _override_text | override.as_posix | 583 | `override.as_posix(data not statically known)` |
| _override_text | os.fspath | 583 | `os.fspath(override)` |
| _override_text | SourceSelectionError | 585 | `SourceSelectionError('source_selection', 'override must be a repository-relative path')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `resolve_source_selection` | `Path(root).resolve` | 606 |
| external_call | `_override_text` | `isinstance` | 583 |
| unresolved_call | `_override_text` | `override.as_posix` | 583 |
| external_call | `_override_text` | `os.fspath` | 583 |
| step_limit | `lay_out` | `first 12 steps` | 0 |
| truncated_flow | `lay_out` | `depth limit` | 0 |

## Behavior

This flow starts at `lay_out` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

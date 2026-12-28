# with_unrecorded_pages

**Entry point:** `with_unrecorded_pages` (`api`)
**Source:** [unrecorded_pages](../modules/unrecorded_pages.md)
**Modules touched:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [canonical_json](../modules/canonical_json.md), [described_pages](../modules/described_pages.md), [io](../modules/io.md), and 15 more

**Complete modules touched:**

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [canonical_json](../modules/canonical_json.md)
- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [page_custody](../modules/page_custody.md)
- [section_ownership](../modules/section_ownership.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_analysis](../modules/sync_analysis.md)
- [sync_manifest](../modules/sync_manifest.md)
- [sync_ownership](../modules/sync_ownership.md)
- [sync_transitions](../modules/sync_transitions.md)
- [unrecorded_pages](../modules/unrecorded_pages.md)
- [validation](../modules/validation.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_surface](../modules/wiki_surface.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as with_unrecorded_pages
    participant p1 as _inspected_pages
    participant p2 as _prior_ownership
    participant p3 as _has_unknown_pages
    participant p4 as _Search.pages
    participant p5 as _Search.other_texts
    participant p6 as _Search.names
    participant p7 as _Decisions.settle
    participant p8 as _recorded_hashes
    participant p9 as _Search
    participant p10 as _in_order
    participant p11 as MergedPages
    participant p12 as _Decisions
    participant p13 as _Records
    participant p14 as _existing_pages
    participant p15 as _page_path
    participant p16 as retired_entity_semantics
    participant p17 as _Decisions._has_page
    participant p18 as _recorded_entity_pages
    participant p19 as _Decisions._settle_second
    participant p20 as decode_markdown_bytes
    participant p21 as described_declaration
    participant p22 as _Search._is_ours
    participant p23 as _Search.record
    participant p24 as _Search._is_from_hidden_merge
    participant p25 as page_text
    participant p26 as _Search.earlier_texts
    participant p27 as retired_entity_mappings
    participant p28 as canonical_path
    participant p29 as sorted (src/llm_wiki_cli/services….py:with_unrecorded_pages)
    participant p30 as _inspected_pages(…).items
    p0->>p1: _inspected_pages
    p0->>p2: _prior_ownership
    p0->>p3: _has_unknown_pages
    p0->>p4: _Search.pages
    p0->>p5: _Search.other_texts
    p0->>p6: _Search.names
    p0->>p7: _Decisions.settle
    p0->>p8: _recorded_hashes
    p0->>p9: _Search
    p0->>p10: _in_order
    p0->>p11: MergedPages
    p0->>p12: _Decisions
    p0->>p13: _Records
    p1->>p14: _existing_pages
    p2->>p15: _page_path
    p5->>p16: retired_entity_semantics
    p7->>p17: _Decisions._has_page
    p2->>p18: _recorded_entity_pages
    p7->>p19: _Decisions._settle_second
    p4->>p20: decode_markdown_bytes
    p4->>p21: described_declaration
    p4->>p22: _Search._is_ours
    p4->>p23: _Search.record
    p4->>p24: _Search._is_from_hidden_merge
    p5->>p25: page_text
    p5->>p26: _Search.earlier_texts
    p2->>p27: retired_entity_mappings
    p15->>p28: canonical_path
    p0-->>p29: sorted (src/llm_wiki_cli/services….py:with_unrecorded_pages)(search.pages(...), key=...)
    p0-->>p30: _inspected_pages(…).items
```

> Call sequence diagram shows 30 of 650 interactions; 620 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 132 (131 omitted); unresolved 1 of 271 (270 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/sync_transitions.py:_existing_pages` | 4 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/sync_transitions.py:_existing_pages` | 4 | - | external | 3 |
| `src/llm_wiki_cli/services/sync_transitions.py:_existing_pages` | 4 | [src/llm_wiki_engine/sync_ownership.py](../modules/sync_ownership.md) | internal | 2 |
| `src/llm_wiki_cli/services/sync_transitions.py:_existing_pages` | 4 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 1 |
| `src/llm_wiki_engine/validation.py:portable_path_key` | 11 | - | unresolved | 1 |
| `src/llm_wiki_engine/validation.py:portable_path_key` | 11 | - | external | 1 |
| `src/llm_wiki_cli/services/sync_transitions.py:_inspected_pages` | 3 | [src/llm_wiki_engine/sync_ownership.py](../modules/sync_ownership.md) | internal | 1 |
| `src/llm_wiki_cli/services/unrecorded_pages.py:_recorded_hashes` | 18 | - | unresolved | 2 |
> Omission summary shows 8 of 213 groups; 205 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 248; effect analysis evaluated: 181, partial: 15, unavailable: 52. Counts include steps omitted from the displayed trace.

Collector observations for 196 source steps with known totals: observed: 961, emitted: 916, omitted: 45. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `with_unrecorded_pages` | `available` | `partial` | `available` | `13` | `12` | `1` |
| `_inspected_pages(…).items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_inspected_pages` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_existing_pages` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `parent.lstat` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `stat.S_ISDIR` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `PageTransitionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `sorted (src/llm_wiki_cli/services…itions.py:_existing_pages)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parent.iterdir` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `path.suffix.casefold` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `portable_path_key` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `unicodedata.normalize(…).casefold` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. with_unrecorded_pages"]
    s2["2. _inspected_pages(…).items"]
    s3["3. _inspected_pages"]
    s4["4. _existing_pages"]
    s5["5. parent.lstat"]
    s6["6. stat.S_ISDIR"]
    s7["7. PageTransitionError"]
    s8["8. sorted (src/llm_wiki_cli/services…itions.py:_existing_pages)"]
    s9["9. parent.iterdir"]
    s10["10. path.suffix.casefold"]
    s11["11. portable_path_key"]
    s12["12. unicodedata.normalize(…).casefold"]
    s1 -. "_inspected_pages(…).items(data not statically known)" .-> s2
    s1 -->|"_inspected_pages(wiki_dir)"| s3
    s3 -->|"_existing_pages(wiki_dir)"| s4
    s4 -. "parent.lstat(data not statically known)" .-> s5
    s4 -. "stat.S_ISDIR(mode)" .-> s6
    s4 -->|"PageTransitionError(...)"| s7
    s4 -. "sorted (src/llm_wiki_cli/services…itions.py:_existing_pages)(parent.iterdir(...))" .-> s8
    s4 -. "parent.iterdir(data not statically known)" .-> s9
    s4 -. "path.suffix.casefold(data not statically known)" .-> s10
    s4 -->|"portable_path_key(relative)"| s11
    s11 -. "unicodedata.normalize(…).casefold(data not statically known)" .-> s12
    click s1 "../modules/unrecorded_pages.md"
    click s3 "../modules/sync_transitions.md"
    click s4 "../modules/sync_transitions.md"
    click s7 "../modules/sync_ownership.md"
    click s11 "../modules/validation.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `with_unrecorded_pages` | `wiki_dir: Path`, `manifest: SyncManifest`, `inventory: Mapping[str, Mapping]`, `commits: WikiCommits`, `layout: Layout`, `trace: Callable[[SyncManifest], Origins]`, `generate: Callable[[ManifestPageSource], str \| None]`, `artifacts` | - | `layout.dropped` | `manifest`, `replace(...)`, `decisions.records.finish(...)` |
| `_inspected_pages(…).items` | - | - | - | - |
| `_inspected_pages` | `wiki_dir: Path` | - | - | `_existing_pages(...)` |
| `_existing_pages` | `wiki_dir: Path` | - | `existing[...]` | `existing` |
| `parent.lstat` | - | - | - | - |
| `stat.S_ISDIR` | - | - | - | - |
| `PageTransitionError` | - | - | - | - |
| `sorted (src/llm_wiki_cli/services…itions.py:_existing_pages)` | - | - | - | - |
| `parent.iterdir` | - | - | - | - |
| `path.suffix.casefold` | - | - | - | - |
| `portable_path_key` | `value: str` | - | - | `...` |
| `unicodedata.normalize(…).casefold` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| with_unrecorded_pages | _inspected_pages(…).items | 649 | `_inspected_pages(wiki_dir).items(data not statically known)` |
| with_unrecorded_pages | _inspected_pages | 649 | `_inspected_pages(wiki_dir)` |
| _inspected_pages | _existing_pages | 386 | `_existing_pages(wiki_dir)` |
| _existing_pages | parent.lstat | 250 | `parent.lstat(data not statically known)` |
| _existing_pages | stat.S_ISDIR | 253 | `stat.S_ISDIR(mode)` |
| _existing_pages | PageTransitionError | 254 | `PageTransitionError(...)` |
| _existing_pages | sorted (src/llm_wiki_cli/services…itions.py:_existing_pages) | 258 | `sorted(parent.iterdir(...))` |
| _existing_pages | parent.iterdir | 258 | `parent.iterdir(data not statically known)` |
| _existing_pages | path.suffix.casefold | 259 | `path.suffix.casefold(data not statically known)` |
| _existing_pages | portable_path_key | 262 | `portable_path_key(relative)` |
| portable_path_key | unicodedata.normalize(…).casefold | 466 | `unicodedata.normalize('NFC', value).casefold(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `with_unrecorded_pages` | `_inspected_pages(wiki_dir).items` | 649 |
| unresolved_call | `_existing_pages` | `parent.lstat` | 250 |
| external_call | `_existing_pages` | `stat.S_ISDIR` | 253 |
| external_call | `_existing_pages` | `sorted` | 258 |
| unresolved_call | `_existing_pages` | `parent.iterdir` | 258 |
| unresolved_call | `_existing_pages` | `path.suffix.casefold` | 259 |
| unresolved_call | `portable_path_key` | `unicodedata.normalize('NFC', value).casefold` | 466 |
| step_limit | `with_unrecorded_pages` | `first 12 steps` | 0 |
| truncated_flow | `with_unrecorded_pages` | `depth limit` | 0 |

## Behavior

This flow starts at `with_unrecorded_pages` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# has_stray_mark

**Entry point:** `has_stray_mark` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md), [wiki_media](../modules/wiki_media.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as has_stray_mark
    participant p1 as versions
    participant p2 as mask_fenced_code_blocks
    participant p3 as _divided
    participant p4 as _fence_marker
    participant p5 as _mask_line
    participant p6 as Versions
    participant p7 as any
    participant p8 as line.rstrip (src/llm_wiki_cli/services…onflicts.py:has_stray_mark)
    participant p9 as re.fullmatch
    participant p10 as content.splitlines
    participant p11 as marks.count
    participant p12 as masked.append
    participant p13 as ''.join (src/llm_wiki_cli/services…erge_conflicts.py:versions)
    participant p14 as ''.join (src/llm_wiki_engine/wiki_…py:mask_fenced_code_blocks)
    participant p15 as text.splitlines
    participant p16 as line.lstrip
    participant p17 as line.endswith
    participant p18 as line.rstrip(…).partition
    participant p19 as stripped.startswith
    participant p20 as len (src/llm_wiki_engine/wiki_media.py:_mask_line)
    participant p21 as line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    participant p22 as len (src/llm_wiki_engine/wiki_media.py:_fence_marker)
    participant p23 as len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    participant p24 as set
    p0->>p1: versions
    p0->>p2: mask_fenced_code_blocks
    p0->>p3: _divided
    p2->>p4: _fence_marker
    p2->>p5: _mask_line
    p1->>p6: Versions
    p0-->>p7: any(...)
    p0-->>p8: line.rstrip (src/llm_wiki_cli/services…onflicts.py:has_stray_mark)
    p0-->>p9: re.fullmatch('<{7} .+|\\|{7} .+|>{7} .+', line.rstrip(...))
    p2-->>p10: content.splitlines(keepends=True)
    p1-->>p11: marks.count(_OURS)
    p1-->>p11: marks.count(_END)
    p2-->>p12: masked.append(_mask_line(...))
    p1-->>p13: ''.join (src/llm_wiki_cli/services…erge_conflicts.py:versions)(...)
    p2-->>p12: masked.append(_mask_line(...))
    p2-->>p12: masked.append(line)
    p2-->>p14: ''.join (src/llm_wiki_engine/wiki_…py:mask_fenced_code_blocks)(masked)
    p3-->>p15: text.splitlines(keepends=True)
    p4-->>p16: line.lstrip
    p5-->>p17: line.endswith('\r\n')
    p3-->>p18: line.rstrip(…).partition(' ')
    p4-->>p19: stripped.startswith('```')
    p5-->>p20: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p21: line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)('\r\n')
    p4-->>p22: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)
    p5-->>p17: line.endswith((...))
    p3-->>p23: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(set(...))
    p4-->>p22: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))
    p5-->>p20: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p24: set(mark)
```

> Call sequence diagram shows 30 of 40 interactions; 10 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 8 of 13 (5 omitted); unresolved 16 of 19 (3 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/merge_conflicts.py:versions` | 2 | [src/llm_wiki_cli/services/merge_conflicts.py](../modules/merge_conflicts.md) | internal | 1 |
| `src/llm_wiki_cli/services/merge_conflicts.py:_divided` | 3 | - | external | 2 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 21 | - | unresolved | 3 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 21 | - | external | 2 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 32 | - | external | 1 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 19 | [src/llm_wiki_engine/wiki_media.py](../modules/wiki_media.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 8, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 33, emitted: 33, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `has_stray_mark` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `versions` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `_divided` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `text.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line.rstrip(…).partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `set` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `marks.count` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `marks.count` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. has_stray_mark"]
    s2["2. versions"]
    s3["3. _divided"]
    s4["4. text.splitlines"]
    s5["5. line.rstrip(…).partition"]
    s6["6. line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s7["7. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s8["8. set"]
    s9["9. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s10["10. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s11["11. marks.count"]
    s12["12. marks.count"]
    s1 -->|"versions(text)"| s2
    s2 -->|"_divided(text)"| s3
    s3 -. "text.splitlines(keepends=True)" .-> s4
    s3 -. "line.rstrip(…).partition(' ')" .-> s5
    s3 -. "line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)('\r\n')" .-> s6
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(set(...))" .-> s7
    s3 -. "set(mark)" .-> s8
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)" .-> s9
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)" .-> s10
    s2 -. "marks.count(_OURS)" .-> s11
    s2 -. "marks.count(_END)" .-> s12
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/merge_conflicts.md"
    click s3 "../modules/merge_conflicts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `has_stray_mark` | `text: str` | - | - | `...` |
| `versions` | `text: str`, `base: str \| None` | `_OURS`, `_END`, `_OURS`, `_THEIRS` | - | `None`, `Versions(...)` |
| `_divided` | `text: str` | `_NEXT`, `_NEXT` | - | - |
| `text.splitlines` | - | - | - | - |
| `line.rstrip(…).partition` | - | - | - | - |
| `line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `set` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `marks.count` | - | - | - | - |
| `marks.count` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| has_stray_mark | versions | 98 | `versions(text)` |
| versions | _divided | 104 | `_divided(text)` |
| _divided | text.splitlines | 80 | `text.splitlines(keepends=True)` |
| _divided | line.rstrip(…).partition | 81 | `line.rstrip('\r\n').partition(' ')` |
| _divided | line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 81 | `line.rstrip('\r\n')` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 83 | `len(set(...))` |
| _divided | set | 83 | `set(mark)` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 83 | `len(mark)` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 84 | `len(mark)` |
| versions | marks.count | 106 | `marks.count(_OURS)` |
| versions | marks.count | 106 | `marks.count(_END)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_divided` | `text.splitlines` | 80 |
| unresolved_call | `_divided` | `line.rstrip('\r\n').partition` | 81 |
| unresolved_call | `_divided` | `line.rstrip` | 81 |
| unresolved_call | `versions` | `marks.count` | 106 |
| step_limit | `has_stray_mark` | `first 12 steps` | 0 |

## Behavior

This flow starts at `has_stray_mark` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# has_open_conflict

**Entry point:** `has_open_conflict` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md), [wiki_media](../modules/wiki_media.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as has_open_conflict
    participant p1 as mask_fenced_code_blocks
    participant p2 as _divided
    participant p3 as _fence_marker
    participant p4 as _mask_line
    participant p5 as any
    participant p6 as text.splitlines
    participant p7 as content.splitlines
    participant p8 as line.rstrip(…).partition
    participant p9 as line.rstrip
    participant p10 as masked.append
    participant p11 as len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    participant p12 as set
    participant p13 as ''.join
    participant p14 as line.lstrip
    participant p15 as line.endswith
    participant p16 as stripped.startswith
    participant p17 as len (src/llm_wiki_engine/wiki_media.py:_mask_line)
    participant p18 as len (src/llm_wiki_engine/wiki_media.py:_fence_marker)
    participant p19 as stripped.lstrip
    p0->>p1: mask_fenced_code_blocks
    p0->>p2: _divided
    p1->>p3: _fence_marker
    p1->>p4: _mask_line
    p0-->>p5: any(...)
    p2-->>p6: text.splitlines(keepends=True)
    p1-->>p7: content.splitlines(keepends=True)
    p2-->>p8: line.rstrip(…).partition(' ')
    p2-->>p9: line.rstrip('\r\n')
    p1-->>p10: masked.append(_mask_line(...))
    p2-->>p11: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(set(...))
    p2-->>p12: set(mark)
    p1-->>p10: masked.append(_mask_line(...))
    p2-->>p11: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)
    p2-->>p11: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)
    p1-->>p10: masked.append(line)
    p1-->>p13: ''.join(masked)
    p3-->>p14: line.lstrip
    p4-->>p15: line.endswith('\r\n')
    p3-->>p16: stripped.startswith('```')
    p4-->>p17: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p18: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)
    p4-->>p15: line.endswith((...))
    p3-->>p18: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))
    p4-->>p17: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p19: stripped.lstrip('`')
    p4-->>p17: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
    p3-->>p16: stripped.startswith('~~~')
    p3-->>p18: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)
    p3-->>p18: len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))
```

> Call sequence diagram shows 30 of 32 interactions; 2 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 12 (0 omitted); unresolved 14 of 15 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 13 | - | unresolved | 1 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 11 | [src/llm_wiki_engine/wiki_media.py](../modules/wiki_media.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 6, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 25, emitted: 25, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. has_open_conflict"]
    s2["2. any"]
    s3["3. _divided"]
    s4["4. text.splitlines"]
    s5["5. line.rstrip(…).partition"]
    s6["6. line.rstrip"]
    s7["7. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s8["8. set"]
    s9["9. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s10["10. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s11["11. mask_fenced_code_blocks"]
    s12["12. content.splitlines"]
    s1 -. "any(...)" .-> s2
    s1 -->|"_divided(...)"| s3
    s3 -. "text.splitlines(keepends=True)" .-> s4
    s3 -. "line.rstrip(…).partition(' ')" .-> s5
    s3 -. "line.rstrip('\r\n')" .-> s6
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(set(...))" .-> s7
    s3 -. "set(mark)" .-> s8
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)" .-> s9
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)" .-> s10
    s1 -->|"mask_fenced_code_blocks(text)"| s11
    s11 -. "content.splitlines(keepends=True)" .-> s12
    b0["mutation masked.append"]
    s11 -. "mutation masked.append" .-> b0
    b1["mutation masked.append"]
    s11 -. "mutation masked.append" .-> b1
    b2["mutation masked.append"]
    s11 -. "mutation masked.append" .-> b2
    click s1 "../modules/merge_conflicts.md"
    click s3 "../modules/merge_conflicts.md"
    click s11 "../modules/wiki_media.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `has_open_conflict` | `text: str`, `everywhere: bool` | `_OURS`, `_THEIRS` | - | `...` |
| `any` | - | - | - | - |
| `_divided` | `text: str` | `_NEXT`, `_NEXT` | - | - |
| `text.splitlines` | - | - | - | - |
| `line.rstrip(…).partition` | - | - | - | - |
| `line.rstrip` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `set` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `mask_fenced_code_blocks` | `content: str` | - | - | `...` |
| `content.splitlines` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| has_open_conflict | any | 92 | `any(...)` |
| has_open_conflict | _divided | 93 | `_divided(...)` |
| _divided | text.splitlines | 80 | `text.splitlines(keepends=True)` |
| _divided | line.rstrip(…).partition | 81 | `line.rstrip('\r\n').partition(' ')` |
| _divided | line.rstrip | 81 | `line.rstrip('\r\n')` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 83 | `len(set(...))` |
| _divided | set | 83 | `set(mark)` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 83 | `len(mark)` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 84 | `len(mark)` |
| has_open_conflict | mask_fenced_code_blocks | 93 | `mask_fenced_code_blocks(text)` |
| mask_fenced_code_blocks | content.splitlines | 138 | `content.splitlines(keepends=True)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `masked.append` | `mask_fenced_code_blocks` | 141 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 152 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 154 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `has_open_conflict` | `any` | 92 |
| unresolved_call | `_divided` | `text.splitlines` | 80 |
| unresolved_call | `_divided` | `line.rstrip('\r\n').partition` | 81 |
| unresolved_call | `_divided` | `line.rstrip` | 81 |
| unresolved_call | `mask_fenced_code_blocks` | `content.splitlines` | 138 |
| step_limit | `has_open_conflict` | `first 12 steps` | 0 |

## Behavior

This flow starts at `has_open_conflict` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

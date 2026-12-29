# combine_log

**Entry point:** `combine_log` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md), [wiki_media](../modules/wiki_media.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as combine_log
    participant p1 as _log_entries
    participant p2 as combine_log.<locals>.day
    participant p3 as mask_fenced_code_blocks
    participant p4 as _fence_marker
    participant p5 as _mask_line
    participant p6 as enumerate
    participant p7 as entries.insert
    participant p8 as len (src/llm_wiki_cli/services…e_conflicts.py:combine_log)
    participant p9 as other_top.splitlines
    participant p10 as line.strip
    participant p11 as top.splitlines
    participant p12 as '\n\n'.join
    participant p13 as (…).join(…).strip
    participant p14 as '\n'.join
    participant p15 as zip
    participant p16 as _DAY.match
    participant p17 as text.splitlines
    participant p18 as mask_fenced_code_blocks(…).splitlines
    participant p19 as visible.startswith
    participant p20 as entries.append
    participant p21 as entry.strip
    participant p22 as content.splitlines
    participant p23 as masked.append
    participant p24 as ''.join
    participant p25 as line.lstrip
    participant p26 as line.endswith
    participant p27 as stripped.startswith
    participant p28 as len (src/llm_wiki_engine/wiki_media.py:_mask_line)
    p0->>p1: _log_entries
    p0->>p2: combine_log.<locals>.day
    p1->>p3: mask_fenced_code_blocks
    p3->>p4: _fence_marker
    p3->>p5: _mask_line
    p0-->>p6: enumerate(entries)
    p0-->>p7: entries.insert(..., entry)
    p0-->>p8: len (src/llm_wiki_cli/services…e_conflicts.py:combine_log)(entries)
    p0-->>p9: other_top.splitlines
    p0-->>p10: line.strip
    p0-->>p11: top.splitlines
    p0-->>p12: '\n\n'.join(...)
    p0-->>p13: (…).join(…).strip('\n')
    p0-->>p14: '\n'.join((...))
    p1-->>p15: zip(text.splitlines(...), ...)
    p2-->>p16: _DAY.match(entry)
    p1-->>p17: text.splitlines
    p1-->>p18: mask_fenced_code_blocks(…).splitlines
    p1-->>p19: visible.startswith(' ')
    p1-->>p20: entries.append(line)
    p1-->>p21: entry.strip('\n')
    p3-->>p22: content.splitlines(keepends=True)
    p3-->>p23: masked.append(_mask_line(...))
    p3-->>p23: masked.append(_mask_line(...))
    p3-->>p23: masked.append(line)
    p3-->>p24: ''.join(masked)
    p4-->>p25: line.lstrip
    p5-->>p26: line.endswith('\r\n')
    p4-->>p27: stripped.startswith('```')
    p5-->>p28: len (src/llm_wiki_engine/wiki_media.py:_mask_line)(line)
```

> Call sequence diagram shows 30 of 44 interactions; 14 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 10 (6 omitted); unresolved 21 of 25 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 8 | - | external | 4 |
| `src/llm_wiki_engine/wiki_media.py:_fence_marker` | 8 | - | unresolved | 3 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 19 | - | unresolved | 1 |
| `src/llm_wiki_engine/wiki_media.py:_mask_line` | 19 | - | external | 2 |
| `src/llm_wiki_engine/wiki_media.py:mask_fenced_code_blocks` | 6 | [src/llm_wiki_engine/wiki_media.py](../modules/wiki_media.md) | internal | 1 |
| `src/llm_wiki_cli/services/merge_conflicts.py:combine_log` | 1 | [src/llm_wiki_cli/services/merge_conflicts.py](../modules/merge_conflicts.md) | internal | 3 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 10, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 33, emitted: 33, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. combine_log"]
    s2["2. _log_entries"]
    s3["3. zip"]
    s4["4. text.splitlines"]
    s5["5. mask_fenced_code_blocks(…).splitlines"]
    s6["6. mask_fenced_code_blocks"]
    s7["7. content.splitlines"]
    s8["8. _fence_marker"]
    s9["9. line.lstrip"]
    s10["10. stripped.startswith"]
    s11["11. len (src/llm_wiki_engine/wiki_media.py:_fence_marker)"]
    s12["12. len (src/llm_wiki_engine/wiki_media.py:_fence_marker)"]
    s1 -->|"_log_entries(files.ours)"| s2
    s2 -. "zip(text.splitlines(...), ...)" .-> s3
    s2 -. "text.splitlines(data not statically known)" .-> s4
    s2 -. "mask_fenced_code_blocks(…).splitlines(…)" .-> s5
    s2 -->|"mask_fenced_code_blocks(text)"| s6
    s6 -. "content.splitlines(keepends=True)" .-> s7
    s6 -->|"_fence_marker(line)"| s8
    s8 -. "line.lstrip(data not statically known)" .-> s9
    s8 -. "stripped.startswith('#96;#96;#96;')" .-> s10
    s8 -. "len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped)" .-> s11
    s8 -. "len (src/llm_wiki_engine/wiki_media.py:_fence_marker)(stripped.lstrip(...))" .-> s12
    b0["mutation entries.insert"]
    s1 -. "mutation entries.insert" .-> b0
    b1["mutation entries.append"]
    s2 -. "mutation entries.append" .-> b1
    b2["mutation masked.append"]
    s6 -. "mutation masked.append" .-> b2
    b3["mutation masked.append"]
    s6 -. "mutation masked.append" .-> b3
    b4["mutation masked.append"]
    s6 -. "mutation masked.append" .-> b4
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/merge_conflicts.md"
    click s6 "../modules/wiki_media.md"
    click s8 "../modules/wiki_media.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `combine_log` | `files: Versions` | - | - | `...` |
| `_log_entries` | `text: str` | - | - | `...` |
| `zip` | - | - | - | - |
| `text.splitlines` | - | - | - | - |
| `mask_fenced_code_blocks(…).splitlines` | - | - | - | - |
| `mask_fenced_code_blocks` | `content: str` | - | - | `...` |
| `content.splitlines` | - | - | - | - |
| `_fence_marker` | `line: str` | - | - | `(...)`, `(...)`, `None` |
| `line.lstrip` | - | - | - | - |
| `stripped.startswith` | - | - | - | - |
| `len (src/llm_wiki_engine/wiki_media.py:_fence_marker)` | - | - | - | - |
| `len (src/llm_wiki_engine/wiki_media.py:_fence_marker)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| combine_log | _log_entries | 261 | `_log_entries(files.ours)` |
| _log_entries | zip | 251 | `zip(text.splitlines(...), ...)` |
| _log_entries | text.splitlines | 251 | `text.splitlines(data not statically known)` |
| _log_entries | mask_fenced_code_blocks(…).splitlines | 251 | `text.splitlines(data not statically known)` |
| _log_entries | mask_fenced_code_blocks | 251 | `mask_fenced_code_blocks(text)` |
| mask_fenced_code_blocks | content.splitlines | 138 | `content.splitlines(keepends=True)` |
| mask_fenced_code_blocks | _fence_marker | 139 | `_fence_marker(line)` |
| _fence_marker | line.lstrip | 255 | `line.lstrip(data not statically known)` |
| _fence_marker | stripped.startswith | 256 | `stripped.startswith('```')` |
| _fence_marker | len (src/llm_wiki_engine/wiki_media.py:_fence_marker) | 257 | `len(stripped)` |
| _fence_marker | len (src/llm_wiki_engine/wiki_media.py:_fence_marker) | 257 | `len(stripped.lstrip(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `entries.insert` | `combine_log` | 274 |
| mutation | `entries.append` | `_log_entries` | 253 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 141 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 152 |
| mutation | `masked.append` | `mask_fenced_code_blocks` | 154 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_log_entries` | `zip` | 251 |
| unresolved_call | `_log_entries` | `text.splitlines` | 251 |
| unresolved_call | `_log_entries` | `mask_fenced_code_blocks(text).splitlines` | 251 |
| unresolved_call | `mask_fenced_code_blocks` | `content.splitlines` | 138 |
| unresolved_call | `_fence_marker` | `line.lstrip` | 255 |
| unresolved_call | `_fence_marker` | `stripped.startswith` | 256 |
| step_limit | `combine_log` | `first 12 steps` | 0 |

## Behavior

This flow starts at `combine_log` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

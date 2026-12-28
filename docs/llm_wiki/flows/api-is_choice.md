# is_choice

**Entry point:** `is_choice` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as is_choice
    participant p1 as text.splitlines (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)
    participant p2 as _divided
    participant p3 as line.rstrip (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)
    participant p4 as waiting[…].append
    participant p5 as waiting.values
    participant p6 as len (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)
    participant p7 as text.splitlines (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    participant p8 as line.rstrip(…).partition
    participant p9 as line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    participant p10 as len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)
    participant p11 as set
    p0-->>p1: text.splitlines (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)
    p0->>p2: _divided
    p0-->>p3: line.rstrip (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)('\r\n')
    p0-->>p4: waiting[…].append(row)
    p0-->>p5: waiting.values
    p0-->>p6: len (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)(taken)
    p0-->>p6: len (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)(taken)
    p0-->>p6: len (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)(lines)
    p2-->>p7: text.splitlines (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(keepends=True)
    p2-->>p8: line.rstrip(…).partition(' ')
    p2-->>p9: line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)('\r\n')
    p2-->>p10: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(set(...))
    p2-->>p11: set(mark)
    p2-->>p10: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)
    p2-->>p10: len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)
```

> Call sequence diagram shows 15 of 15 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 7 (0 omitted); unresolved 7 of 7 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 11, emitted: 11, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. is_choice"]
    s2["2. text.splitlines (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)"]
    s3["3. _divided"]
    s4["4. text.splitlines (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s5["5. line.rstrip(…).partition"]
    s6["6. line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s7["7. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s8["8. set"]
    s9["9. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s10["10. len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)"]
    s11["11. line.rstrip (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)"]
    s12["12. waiting[…].append"]
    s1 -. "text.splitlines (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)(data not statically known)" .-> s2
    s1 -->|"_divided(conflicts)"| s3
    s3 -. "text.splitlines (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(keepends=True)" .-> s4
    s3 -. "line.rstrip(…).partition(' ')" .-> s5
    s3 -. "line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)('\r\n')" .-> s6
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(set(...))" .-> s7
    s3 -. "set(mark)" .-> s8
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)" .-> s9
    s3 -. "len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)(mark)" .-> s10
    s1 -. "line.rstrip (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)('\r\n')" .-> s11
    s1 -. "waiting[…].append(row)" .-> s12
    click s1 "../modules/merge_conflicts.md"
    click s3 "../modules/merge_conflicts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `is_choice` | `text: str`, `conflicts: str` | `_OURS`, `_THEIRS`, `_END`, `_OURS`, `_THEIRS` | - | `...` |
| `text.splitlines (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)` | - | - | - | - |
| `_divided` | `text: str` | `_NEXT`, `_NEXT` | - | - |
| `text.splitlines (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `line.rstrip(…).partition` | - | - | - | - |
| `line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `set` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `len (src/llm_wiki_cli/services…erge_conflicts.py:_divided)` | - | - | - | - |
| `line.rstrip (src/llm_wiki_cli/services…rge_conflicts.py:is_choice)` | - | - | - | - |
| `waiting[…].append` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| is_choice | text.splitlines (src/llm_wiki_cli/services…rge_conflicts.py:is_choice) | 114 | `text.splitlines(data not statically known)` |
| is_choice | _divided | 115 | `_divided(conflicts)` |
| _divided | text.splitlines (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 80 | `text.splitlines(keepends=True)` |
| _divided | line.rstrip(…).partition | 81 | `line.rstrip('\r\n').partition(' ')` |
| _divided | line.rstrip (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 81 | `line.rstrip('\r\n')` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 83 | `len(set(...))` |
| _divided | set | 83 | `set(mark)` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 83 | `len(mark)` |
| _divided | len (src/llm_wiki_cli/services…erge_conflicts.py:_divided) | 84 | `len(mark)` |
| is_choice | line.rstrip (src/llm_wiki_cli/services…rge_conflicts.py:is_choice) | 116 | `line.rstrip('\r\n')` |
| is_choice | waiting[…].append | 118 | `waiting[part].append(row)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `is_choice` | `text.splitlines` | 114 |
| unresolved_call | `_divided` | `text.splitlines` | 80 |
| unresolved_call | `_divided` | `line.rstrip('\r\n').partition` | 81 |
| unresolved_call | `_divided` | `line.rstrip` | 81 |
| unresolved_call | `is_choice` | `line.rstrip` | 116 |
| unresolved_call | `is_choice` | `waiting[part].append` | 118 |
| step_limit | `is_choice` | `first 12 steps` | 0 |

## Behavior

This flow starts at `is_choice` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

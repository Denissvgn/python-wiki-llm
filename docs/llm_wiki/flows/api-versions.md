# versions

**Entry point:** `versions` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as versions
    participant p1 as _divided
    participant p2 as marks.count
    participant p3 as ''.join
    participant p4 as Versions
    participant p5 as text.splitlines
    participant p6 as line.rstrip(…).partition
    participant p7 as line.rstrip
    participant p8 as len
    participant p9 as set
    p0->>p1: _divided
    p0-->>p2: marks.count(_OURS)
    p0-->>p2: marks.count(_END)
    p0-->>p3: ''.join(...)
    p0->>p4: Versions
    p1-->>p5: text.splitlines(keepends=True)
    p1-->>p6: line.rstrip(…).partition(' ')
    p1-->>p7: line.rstrip('\r\n')
    p1-->>p8: len(set(...))
    p1-->>p9: set(mark)
    p1-->>p8: len(mark)
    p1-->>p8: len(mark)
```

> Call sequence diagram shows 12 of 12 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 11, emitted: 11, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `versions` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `_divided` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `text.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line.rstrip(…).partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `line.rstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `set` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `marks.count` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `marks.count` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `''.join` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. versions"]
    s2["2. _divided"]
    s3["3. text.splitlines"]
    s4["4. line.rstrip(…).partition"]
    s5["5. line.rstrip"]
    s6["6. len"]
    s7["7. set"]
    s8["8. len"]
    s9["9. len"]
    s10["10. marks.count"]
    s11["11. marks.count"]
    s12["12. ''.join"]
    s1 -->|"_divided(text)"| s2
    s2 -. "text.splitlines(keepends=True)" .-> s3
    s2 -. "line.rstrip(…).partition(' ')" .-> s4
    s2 -. "line.rstrip('\r\n')" .-> s5
    s2 -. "len(set(...))" .-> s6
    s2 -. "set(mark)" .-> s7
    s2 -. "len(mark)" .-> s8
    s2 -. "len(mark)" .-> s9
    s1 -. "marks.count(_OURS)" .-> s10
    s1 -. "marks.count(_END)" .-> s11
    s1 -. "''.join(...)" .-> s12
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/merge_conflicts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `versions` | `text: str`, `base: str \| None` | `_OURS`, `_END`, `_OURS`, `_THEIRS` | - | `None`, `Versions(...)` |
| `_divided` | `text: str` | `_NEXT`, `_NEXT` | - | - |
| `text.splitlines` | - | - | - | - |
| `line.rstrip(…).partition` | - | - | - | - |
| `line.rstrip` | - | - | - | - |
| `len` | - | - | - | - |
| `set` | - | - | - | - |
| `len` | - | - | - | - |
| `len` | - | - | - | - |
| `marks.count` | - | - | - | - |
| `marks.count` | - | - | - | - |
| `''.join` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| versions | _divided | 104 | `_divided(text)` |
| _divided | text.splitlines | 80 | `text.splitlines(keepends=True)` |
| _divided | line.rstrip(…).partition | 81 | `line.rstrip('\r\n').partition(' ')` |
| _divided | line.rstrip | 81 | `line.rstrip('\r\n')` |
| _divided | len | 83 | `len(set(...))` |
| _divided | set | 83 | `set(mark)` |
| _divided | len | 83 | `len(mark)` |
| _divided | len | 84 | `len(mark)` |
| versions | marks.count | 106 | `marks.count(_OURS)` |
| versions | marks.count | 106 | `marks.count(_END)` |
| versions | ''.join | 108 | `''.join(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_divided` | `text.splitlines` | 80 |
| unresolved_call | `_divided` | `line.rstrip('\r\n').partition` | 81 |
| unresolved_call | `_divided` | `line.rstrip` | 81 |
| unresolved_call | `versions` | `marks.count` | 106 |
| unresolved_call | `versions` | `''.join` | 108 |
| step_limit | `versions` | `first 12 steps` | 0 |

## Behavior

This flow starts at `versions` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

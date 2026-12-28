# combine_whole

**Entry point:** `combine_whole` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as combine_whole
    participant p1 as _Choice
    participant p2 as _Choice.result
    participant p3 as choose
    participant p4 as text.strip
    participant p5 as Combined
    participant p6 as tuple
    p0->>p1: _Choice
    p0->>p2: _Choice.result
    p0-->>p3: choose((...), files.ours, files.theirs, files.base, ..., chosen)
    p0-->>p4: text.strip
    p2->>p5: Combined
    p2-->>p6: tuple(self.undecided)
    p2-->>p6: tuple(self.lost)
```

> Call sequence diagram shows 7 of 7 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 2 of 2 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 3, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 12, emitted: 12, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `combine_whole` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_Choice` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_Choice.result` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `Combined` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `tuple` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `tuple` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `choose` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `text.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. combine_whole"]
    s2["2. _Choice"]
    s3["3. _Choice.result"]
    s4["4. Combined"]
    s5["5. tuple"]
    s6["6. tuple"]
    s7["7. choose"]
    s8["8. text.strip"]
    s1 -->|"_Choice(data not statically known)"| s2
    s1 -->|"_Choice.result(choose(...))"| s3
    s3 -->|"Combined(text, tuple(...), tuple(...), self.writers)"| s4
    s3 -. "tuple(self.undecided)" .-> s5
    s3 -. "tuple(self.lost)" .-> s6
    s1 -. "choose((...), files.ours, files.theirs, files.base, ..., chosen)" .-> s7
    s1 -. "text.strip(data not statically known)" .-> s8
    click s1 "../modules/merge_conflicts.md"
    click s2 "../modules/merge_conflicts.md"
    click s3 "../modules/merge_conflicts.md"
    click s4 "../modules/merge_conflicts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `combine_whole` | `files: Versions`, `chosen: Iterable[str]` | `WHOLE_PAGE` | - | `choose.result(...)` |
| `_Choice` | - | - | `self.undecided`, `self.lost`, `self.writers` | - |
| `_Choice.result` | `text: str` | `self.undecided`, `self.lost`, `self.writers` | - | `Combined(...)` |
| `Combined` | - | - | - | - |
| `tuple` | - | - | - | - |
| `tuple` | - | - | - | - |
| `choose` | - | - | - | - |
| `text.strip` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| combine_whole | _Choice | 202 | `_Choice(data not statically known)` |
| combine_whole | _Choice.result | 203 | `choose.result(choose(...))` |
| _Choice.result | Combined | 197 | `Combined(text, tuple(...), tuple(...), self.writers)` |
| _Choice.result | tuple | 197 | `tuple(self.undecided)` |
| _Choice.result | tuple | 197 | `tuple(self.lost)` |
| combine_whole | choose | 203 | `choose((...), files.ours, files.theirs, files.base, ..., chosen)` |
| combine_whole | text.strip | 203 | `text.strip(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `combine_whole` | `choose` | 203 |
| unresolved_call | `combine_whole` | `text.strip` | 203 |

## Behavior

This flow starts at `combine_whole` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

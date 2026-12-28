# listed

**Entry point:** `listed` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [wiki_merge](../modules/wiki_merge.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as listed
    participant p1 as ', '.join
    participant p2 as len
    p0-->>p1: ', '.join(...)
    p0-->>p2: len(paths)
    p0-->>p2: len(paths)
```

> Call sequence diagram shows 3 of 3 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 3, emitted: 3, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. listed"]
    s2["2. ', '.join"]
    s3["3. len"]
    s4["4. len"]
    s1 -. "', '.join(...)" .-> s2
    s1 -. "len(paths)" .-> s3
    s1 -. "len(paths)" .-> s4
    click s1 "../modules/wiki_merge.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `listed` | `paths: list[str]`, `limit: int` | - | - | `...` |
| `', '.join` | - | - | - | - |
| `len` | - | - | - | - |
| `len` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| listed | ', '.join | 62 | `', '.join(...)` |
| listed | len | 62 | `len(paths)` |
| listed | len | 62 | `len(paths)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `listed` | `', '.join` | 62 |

## Behavior

This flow starts at `listed` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# is_same_text

**Entry point:** `is_same_text` (`api`)
**Source:** [wiki_commits](../modules/wiki_commits.md)
**Modules touched:** [wiki_commits](../modules/wiki_commits.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as is_same_text
    participant p1 as _with_plain_line_ends
    participant p2 as data.replace
    p0->>p1: _with_plain_line_ends
    p0->>p1: _with_plain_line_ends
    p1-->>p2: data.replace(b'\r\n', b'\n')
```

> Call sequence diagram shows 3 of 3 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 3, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 7, emitted: 7, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. is_same_text"]
    s2["2. _with_plain_line_ends"]
    s3["3. data.replace"]
    s4["4. _with_plain_line_ends"]
    s1 -->|"_with_plain_line_ends(left)"| s2
    s2 -. "data.replace(b'\r\n', b'\n')" .-> s3
    s1 -->|"_with_plain_line_ends(right)"| s4
    click s1 "../modules/wiki_commits.md"
    click s2 "../modules/wiki_commits.md"
    click s4 "../modules/wiki_commits.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `is_same_text` | `left: bytes \| None`, `right: bytes \| None` | - | - | `...` |
| `_with_plain_line_ends` | `data: bytes` | - | - | `data.replace(...)` |
| `data.replace` | - | - | - | - |
| `_with_plain_line_ends` | `data: bytes` | - | - | `data.replace(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| is_same_text | _with_plain_line_ends | 798 | `_with_plain_line_ends(left)` |
| _with_plain_line_ends | data.replace | 793 | `data.replace(b'\r\n', b'\n')` |
| is_same_text | _with_plain_line_ends | 798 | `_with_plain_line_ends(right)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_with_plain_line_ends` | `data.replace` | 793 |

## Behavior

This flow starts at `is_same_text` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

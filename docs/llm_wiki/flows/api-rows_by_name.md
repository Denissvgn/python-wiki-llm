# rows_by_name

**Entry point:** `rows_by_name` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as rows_by_name
    participant p1 as defaultdict
    participant p2 as groups[…].append
    p0-->>p1: defaultdict(list)
    p0-->>p2: groups[…].append(cell)
```

> Call sequence diagram shows 2 of 2 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 2, emitted: 2, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. rows_by_name"]
    s2["2. defaultdict"]
    s3["3. groups[…].append"]
    s1 -. "defaultdict(list)" .-> s2
    s1 -. "groups[…].append(cell)" .-> s3
    click s1 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `rows_by_name` | `cells: Iterable[TableDescriptionCell]` | - | - | `groups` |
| `defaultdict` | - | - | - | - |
| `groups[…].append` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| rows_by_name | defaultdict | 674 | `defaultdict(list)` |
| rows_by_name | groups[…].append | 676 | `groups[cell.key].append(cell)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `rows_by_name` | `defaultdict` | 674 |
| unresolved_call | `rows_by_name` | `groups[cell.key].append` | 676 |

## Behavior

This flow starts at `rows_by_name` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

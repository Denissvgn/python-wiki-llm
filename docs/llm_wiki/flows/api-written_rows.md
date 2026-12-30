# written_rows

**Entry point:** `written_rows` (`api`)
**Source:** [markdown_sections](../modules/markdown_sections.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as written_rows
    participant p1 as len
    participant p2 as WrittenRow
    participant p3 as zip
    p0-->>p1: len(cells)
    p0-->>p1: len(texts)
    p0->>p2: WrittenRow
    p0-->>p3: zip(cells, texts)
```

> Call sequence diagram shows 4 of 4 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 3 (0 omitted); unresolved 0 of 0 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 3, emitted: 3, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `written_rows` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `len` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `WrittenRow` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `zip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. written_rows"]
    s2["2. len"]
    s3["3. len"]
    s4["4. WrittenRow"]
    s5["5. zip"]
    s1 -. "len(cells)" .-> s2
    s1 -. "len(texts)" .-> s3
    s1 -->|"WrittenRow(...)"| s4
    s1 -. "zip(cells, texts)" .-> s5
    click s1 "../modules/markdown_sections.md"
    click s4 "../modules/markdown_sections.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `written_rows` | `cells: Sequence[TableDescriptionCell]`, `texts: Sequence[tuple[str, ...]]` | - | - | `...` |
| `len` | - | - | - | - |
| `len` | - | - | - | - |
| `WrittenRow` | - | - | - | - |
| `zip` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| written_rows | len | 703 | `len(cells)` |
| written_rows | len | 703 | `len(texts)` |
| written_rows | WrittenRow | 703 | `WrittenRow(...)` |
| written_rows | zip | 703 | `zip(cells, texts)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `written_rows` | `zip` | 703 |

## Behavior

This flow starts at `written_rows` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

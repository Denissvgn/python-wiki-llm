# names_by_identity

**Entry point:** `names_by_identity` (`api`)
**Source:** [governed_names](../modules/governed_names.md)
**Modules touched:** [governed_names](../modules/governed_names.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as names_by_identity
    participant p1 as concept.locator.casefold
    participant p2 as ledger.concepts.items
    participant p3 as ledger.aliases.values
    participant p4 as names[…].add
    participant p5 as alias.value.casefold
    p0-->>p1: concept.locator.casefold
    p0-->>p2: ledger.concepts.items
    p0-->>p3: ledger.aliases.values
    p0-->>p4: names[…].add(alias.value.casefold(...))
    p0-->>p5: alias.value.casefold
```

> Call sequence diagram shows 5 of 5 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 3, emitted: 3, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. names_by_identity"]
    s2["2. concept.locator.casefold"]
    s3["3. ledger.concepts.items"]
    s4["4. ledger.aliases.values"]
    s5["5. names[…].add"]
    s6["6. alias.value.casefold"]
    s1 -. "concept.locator.casefold(data not statically known)" .-> s2
    s1 -. "ledger.concepts.items(data not statically known)" .-> s3
    s1 -. "ledger.aliases.values(data not statically known)" .-> s4
    s1 -. "names[…].add(alias.value.casefold(...))" .-> s5
    s1 -. "alias.value.casefold(data not statically known)" .-> s6
    click s1 "../modules/governed_names.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `names_by_identity` | `ledger: GovernanceLedger` | `ALIAS_LOCATOR` | - | `names` |
| `concept.locator.casefold` | - | - | - | - |
| `ledger.concepts.items` | - | - | - | - |
| `ledger.aliases.values` | - | - | - | - |
| `names[…].add` | - | - | - | - |
| `alias.value.casefold` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| names_by_identity | concept.locator.casefold | 33 | `concept.locator.casefold(data not statically known)` |
| names_by_identity | ledger.concepts.items | 33 | `ledger.concepts.items(data not statically known)` |
| names_by_identity | ledger.aliases.values | 34 | `ledger.aliases.values(data not statically known)` |
| names_by_identity | names[…].add | 36 | `names[alias.uid].add(alias.value.casefold(...))` |
| names_by_identity | alias.value.casefold | 36 | `alias.value.casefold(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `names_by_identity` | `concept.locator.casefold` | 33 |
| unresolved_call | `names_by_identity` | `ledger.concepts.items` | 33 |
| unresolved_call | `names_by_identity` | `ledger.aliases.values` | 34 |
| unresolved_call | `names_by_identity` | `names[alias.uid].add` | 36 |
| unresolved_call | `names_by_identity` | `alias.value.casefold` | 36 |

## Behavior

This flow starts at `names_by_identity` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# governed_names

**Entry point:** `governed_names` (`api`)
**Source:** [governed_names](../modules/governed_names.md)
**Modules touched:** [governed_names](../modules/governed_names.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as governed_names
    participant p1 as names_by_identity(…).items
    participant p2 as names_by_identity
    participant p3 as concept.locator.casefold
    participant p4 as ledger.concepts.items
    participant p5 as ledger.aliases.values
    participant p6 as names[…].add
    participant p7 as alias.value.casefold
    p0-->>p1: names_by_identity(…).items
    p0->>p2: names_by_identity
    p2-->>p3: concept.locator.casefold
    p2-->>p4: ledger.concepts.items
    p2-->>p5: ledger.aliases.values
    p2-->>p6: names[…].add(alias.value.casefold(...))
    p2-->>p7: alias.value.casefold
```

> Call sequence diagram shows 7 of 7 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 5, emitted: 5, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. governed_names"]
    s2["2. names_by_identity(…).items"]
    s3["3. names_by_identity"]
    s4["4. concept.locator.casefold"]
    s5["5. ledger.concepts.items"]
    s6["6. ledger.aliases.values"]
    s7["7. names[…].add"]
    s8["8. alias.value.casefold"]
    s1 -. "names_by_identity(…).items(data not statically known)" .-> s2
    s1 -->|"names_by_identity(ledger)"| s3
    s3 -. "concept.locator.casefold(data not statically known)" .-> s4
    s3 -. "ledger.concepts.items(data not statically known)" .-> s5
    s3 -. "ledger.aliases.values(data not statically known)" .-> s6
    s3 -. "names[…].add(alias.value.casefold(...))" .-> s7
    s3 -. "alias.value.casefold(data not statically known)" .-> s8
    click s1 "../modules/governed_names.md"
    click s3 "../modules/governed_names.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `governed_names` | `ledger: GovernanceLedger \| None` | - | - | `...` |
| `names_by_identity(…).items` | - | - | - | - |
| `names_by_identity` | `ledger: GovernanceLedger` | `ALIAS_LOCATOR` | - | `names` |
| `concept.locator.casefold` | - | - | - | - |
| `ledger.concepts.items` | - | - | - | - |
| `ledger.aliases.values` | - | - | - | - |
| `names[…].add` | - | - | - | - |
| `alias.value.casefold` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| governed_names | names_by_identity(…).items | 42 | `names_by_identity(ledger).items(data not statically known)` |
| governed_names | names_by_identity | 42 | `names_by_identity(ledger)` |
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
| unresolved_call | `governed_names` | `names_by_identity(ledger).items` | 42 |
| unresolved_call | `names_by_identity` | `concept.locator.casefold` | 33 |
| unresolved_call | `names_by_identity` | `ledger.concepts.items` | 33 |
| unresolved_call | `names_by_identity` | `ledger.aliases.values` | 34 |
| unresolved_call | `names_by_identity` | `names[alias.uid].add` | 36 |
| unresolved_call | `names_by_identity` | `alias.value.casefold` | 36 |

## Behavior

This flow starts at `governed_names` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

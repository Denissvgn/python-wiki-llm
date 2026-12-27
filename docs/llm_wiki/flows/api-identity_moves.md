# identity_moves

**Entry point:** `identity_moves` (`api`)
**Source:** [governed_names](../modules/governed_names.md)
**Modules touched:** [governed_names](../modules/governed_names.md), [sync_ownership](../modules/sync_ownership.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as identity_moves
    participant p1 as _pages
    participant p2 as governed_names
    participant p3 as names.get
    participant p4 as page.name.casefold
    participant p5 as owners.setdefault
    participant p6 as next
    participant p7 as _taken
    participant p8 as PageTransitionError
    participant p9 as owners.items
    participant p10 as concept.locator.casefold (src/llm_wiki_cli/services…ed_names.py:identity_moves)
    participant p11 as concepts.items
    participant p12 as present_names.get
    participant p13 as owners.get
    participant p14 as _Page
    participant p15 as names_by_identity(…).items
    participant p16 as names_by_identity
    participant p17 as concept.locator.casefold (src/llm_wiki_cli/services…names.py:names_by_identity)
    participant p18 as ledger.concepts.items
    participant p19 as ledger.aliases.values
    participant p20 as names[…].add
    participant p21 as alias.value.casefold
    p0->>p1: _pages
    p0->>p2: governed_names
    p0-->>p3: names.get(page.name.casefold(...))
    p0-->>p4: page.name.casefold
    p0-->>p5: owners.setdefault(uid, page)
    p0-->>p6: next(..., None)
    p0->>p7: _taken
    p0->>p8: PageTransitionError
    p0-->>p9: owners.items
    p0-->>p10: concept.locator.casefold (src/llm_wiki_cli/services…ed_names.py:identity_moves)
    p0-->>p11: concepts.items
    p0-->>p12: present_names.get(page.before)
    p0-->>p4: page.name.casefold
    p0-->>p13: owners.get(uid)
    p0->>p7: _taken
    p1->>p14: _Page
    p2-->>p15: names_by_identity(…).items
    p7->>p8: PageTransitionError
    p1->>p14: _Page
    p2->>p16: names_by_identity
    p7->>p8: PageTransitionError
    p16-->>p17: concept.locator.casefold (src/llm_wiki_cli/services…names.py:names_by_identity)
    p16-->>p18: ledger.concepts.items
    p16-->>p19: ledger.aliases.values
    p16-->>p20: names[…].add(alias.value.casefold(...))
    p16-->>p21: alias.value.casefold
```

> Call sequence diagram shows 26 of 26 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 15 of 15 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 11; effect analysis evaluated: 6, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 21, emitted: 21, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `identity_moves` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_pages` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_Page` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_Page` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `governed_names` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `names_by_identity(…).items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `names_by_identity` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `concept.locator.casefold (src/llm_wiki_cli/services…names.py:names_by_identity)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ledger.concepts.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ledger.aliases.values` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `names[…].add` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `alias.value.casefold` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. identity_moves"]
    s2["2. _pages"]
    s3["3. _Page"]
    s4["4. _Page"]
    s5["5. governed_names"]
    s6["6. names_by_identity(…).items"]
    s7["7. names_by_identity"]
    s8["8. concept.locator.casefold (src/llm_wiki_cli/services…names.py:names_by_identity)"]
    s9["9. ledger.concepts.items"]
    s10["10. ledger.aliases.values"]
    s11["11. names[…].add"]
    s12["12. alias.value.casefold"]
    s1 -->|"_pages(plan)"| s2
    s2 -->|"_Page(item.final_path, item.old_path, item.owner, item.previous_owner, former=False)"| s3
    s2 -->|"_Page(page.final_path, page.old_path, page.recorded, page.recorded, former=True)"| s4
    s1 -->|"governed_names(ledger)"| s5
    s5 -. "names_by_identity(…).items(data not statically known)" .-> s6
    s5 -->|"names_by_identity(ledger)"| s7
    s7 -. "concept.locator.casefold (src/llm_wiki_cli/services…names.py:names_by_identity)(data not statically known)" .-> s8
    s7 -. "ledger.concepts.items(data not statically known)" .-> s9
    s7 -. "ledger.aliases.values(data not statically known)" .-> s10
    s7 -. "names[…].add(alias.value.casefold(...))" .-> s11
    s7 -. "alias.value.casefold(data not statically known)" .-> s12
    click s1 "../modules/governed_names.md"
    click s2 "../modules/governed_names.md"
    click s3 "../modules/governed_names.md"
    click s4 "../modules/governed_names.md"
    click s5 "../modules/governed_names.md"
    click s7 "../modules/governed_names.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `identity_moves` | `plan: PageTransitionPlan`, `ledger: GovernanceLedger \| None` | `_RENAME` | - | `moves` |
| `_pages` | `plan: PageTransitionPlan` | - | - | `[...]` |
| `_Page` | - | - | - | - |
| `_Page` | - | - | - | - |
| `governed_names` | `ledger: GovernanceLedger \| None` | - | - | `...` |
| `names_by_identity(…).items` | - | - | - | - |
| `names_by_identity` | `ledger: GovernanceLedger` | `ALIAS_LOCATOR` | - | `names` |
| `concept.locator.casefold (src/llm_wiki_cli/services…names.py:names_by_identity)` | - | - | - | - |
| `ledger.concepts.items` | - | - | - | - |
| `ledger.aliases.values` | - | - | - | - |
| `names[…].add` | - | - | - | - |
| `alias.value.casefold` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| identity_moves | _pages | 99 | `_pages(plan)` |
| _pages | _Page | 81 | `_Page(item.final_path, item.old_path, item.owner, item.previous_owner, former=False)` |
| _pages | _Page | 82 | `_Page(page.final_path, page.old_path, page.recorded, page.recorded, former=True)` |
| identity_moves | governed_names | 99 | `governed_names(ledger)` |
| governed_names | names_by_identity(…).items | 42 | `names_by_identity(ledger).items(data not statically known)` |
| governed_names | names_by_identity | 42 | `names_by_identity(ledger)` |
| names_by_identity | concept.locator.casefold (src/llm_wiki_cli/services…names.py:names_by_identity) | 33 | `concept.locator.casefold(data not statically known)` |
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
| step_limit | `identity_moves` | `first 12 steps` | 0 |

## Behavior

This flow starts at `identity_moves` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

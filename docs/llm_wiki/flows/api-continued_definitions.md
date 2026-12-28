# continued_definitions

**Entry point:** `continued_definitions` (`api`)
**Source:** [page_custody](../modules/page_custody.md)
**Modules touched:** [page_custody](../modules/page_custody.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as continued_definitions
    participant p1 as _match
    participant p2 as _cheapest
    participant p3 as _as_numbers
    participant p4 as min
    participant p5 as definitions
    participant p6 as item.changes
    participant p7 as item.is_back
    participant p8 as bool
    participant p9 as any
    participant p10 as set
    participant p11 as sorted
    participant p12 as product
    participant p13 as back.values
    participant p14 as unchanged.add
    participant p15 as kept.items
    participant p16 as cost
    participant p17 as new_page
    participant p18 as range (src/llm_wiki_cli/services/page_custody.py:_match)
    participant p19 as len (src/llm_wiki_cli/services/page_custody.py:_match)
    participant p20 as enumerate
    participant p21 as zip
    participant p22 as len (src/llm_wiki_cli/services/page_custody.py:_cheapest)
    participant p23 as len (src/llm_wiki_cli/services…age_custody.py:_as_numbers)
    participant p24 as max
    participant p25 as range (src/llm_wiki_cli/services/page_custody.py:_cheapest)
    p0->>p1: _match
    p1->>p2: _cheapest
    p1->>p3: _as_numbers
    p1-->>p4: min(..., default=None)
    p0-->>p5: definitions(later)
    p0-->>p5: definitions(earlier)
    p1-->>p6: item.changes(known)
    p1-->>p7: item.is_back(known)
    p1-->>p8: bool(back)
    p1-->>p9: any(...)
    p1-->>p10: set
    p1-->>p11: sorted(product(...), key=...)
    p1-->>p12: product(current, recorded)
    p1-->>p13: back.values
    p1-->>p14: unchanged.add(item.owner)
    p1-->>p4: min(..., default=inf)
    p1-->>p15: kept.items
    p1-->>p16: cost(item, known, former)
    p1-->>p17: new_page(item)
    p1-->>p18: range (src/llm_wiki_cli/services/page_custody.py:_match)(len(...))
    p1-->>p19: len (src/llm_wiki_cli/services/page_custody.py:_match)(current)
    p1-->>p20: enumerate(current)
    p1-->>p21: zip(current, _cheapest(...))
    p1-->>p19: len (src/llm_wiki_cli/services/page_custody.py:_match)(pages)
    p2-->>p22: len (src/llm_wiki_cli/services/page_custody.py:_cheapest)(costs)
    p3-->>p23: len (src/llm_wiki_cli/services…age_custody.py:_as_numbers)(costs)
    p2-->>p22: len (src/llm_wiki_cli/services/page_custody.py:_cheapest)(costs[...])
    p3-->>p24: max(..., default=0)
    p2-->>p25: range (src/llm_wiki_cli/services/page_custody.py:_cheapest)(1, ...)
    p3-->>p23: len (src/llm_wiki_cli/services…age_custody.py:_as_numbers)(costs)
```

> Call sequence diagram shows 30 of 37 interactions; 7 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 18 of 25 (7 omitted); unresolved 9 of 9 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/page_custody.py:_cheapest` | 21 | - | external | 5 |
| `src/llm_wiki_cli/services/page_custody.py:_as_numbers` | 30 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 4, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 27, emitted: 27, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. continued_definitions"]
    s2["2. _match"]
    s3["3. item.changes"]
    s4["4. min"]
    s5["5. item.is_back"]
    s6["6. bool"]
    s7["7. any"]
    s8["8. set"]
    s9["9. sorted"]
    s10["10. product"]
    s11["11. back.values"]
    s12["12. unchanged.add"]
    s1 -->|"_match(definitions(...), definitions(...), [...])"| s2
    s2 -. "item.changes(known)" .-> s3
    s2 -. "min(..., default=None)" .-> s4
    s2 -. "item.is_back(known)" .-> s5
    s2 -. "bool(back)" .-> s6
    s2 -. "any(...)" .-> s7
    s2 -. "set(data not statically known)" .-> s8
    s2 -. "sorted(product(...), key=...)" .-> s9
    s2 -. "product(current, recorded)" .-> s10
    s2 -. "back.values(data not statically known)" .-> s11
    s2 -. "unchanged.add(item.owner)" .-> s12
    b0["mutation unchanged.add"]
    s2 -. "mutation unchanged.add" .-> b0
    click s1 "../modules/page_custody.md"
    click s2 "../modules/page_custody.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `continued_definitions` | `earlier: SyncManifest`, `later: SyncManifest`, `source: str`, `name: str` | - | - | `_match(...)` |
| `_match` | `current: list[_Definition]`, `recorded: list[_Definition]`, `revivable: list[_Definition]`, `moved: bool` | `inf` | `kept[...]` | `...` |
| `item.changes` | - | - | - | - |
| `min` | - | - | - | - |
| `item.is_back` | - | - | - | - |
| `bool` | - | - | - | - |
| `any` | - | - | - | - |
| `set` | - | - | - | - |
| `sorted` | - | - | - | - |
| `product` | - | - | - | - |
| `back.values` | - | - | - | - |
| `unchanged.add` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| continued_definitions | _match | 528 | `_match(definitions(...), definitions(...), [...])` |
| _match | item.changes | 450 | `item.changes(known)` |
| _match | min | 451 | `min(..., default=None)` |
| _match | item.is_back | 452 | `item.is_back(known)` |
| _match | bool | 455 | `bool(back)` |
| _match | any | 455 | `any(...)` |
| _match | set | 457 | `set(data not statically known)` |
| _match | sorted | 458 | `sorted(product(...), key=...)` |
| _match | product | 458 | `product(current, recorded)` |
| _match | back.values | 460 | `back.values(data not statically known)` |
| _match | unchanged.add | 462 | `unchanged.add(item.owner)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `unchanged.add` | `_match` | 462 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_match` | `item.changes` | 450 |
| external_call | `_match` | `min` | 451 |
| unresolved_call | `_match` | `item.is_back` | 452 |
| external_call | `_match` | `any` | 455 |
| external_call | `_match` | `sorted` | 458 |
| external_call | `_match` | `product` | 458 |
| unresolved_call | `_match` | `back.values` | 460 |
| step_limit | `continued_definitions` | `first 12 steps` | 0 |

## Behavior

This flow starts at `continued_definitions` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

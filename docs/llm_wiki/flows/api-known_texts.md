# known_texts

**Entry point:** `known_texts` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as known_texts
    participant p1 as (…).items
    participant p2 as isinstance
    participant p3 as result.setdefault
    participant p4 as texts.items
    participant p5 as rows.get
    participant p6 as result.get
    p0-->>p1: (…).items
    p0-->>p2: isinstance(texts, Mapping)
    p0-->>p3: result.setdefault(group, {...})
    p0-->>p4: texts.items
    p0-->>p5: rows.get(name, (...))
    p0-->>p2: isinstance(forms, str)
    p0-->>p6: result.get(group, (...))
    p0-->>p2: isinstance(texts, str)
```

> Call sequence diagram shows 8 of 8 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 3 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 5, emitted: 5, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. known_texts"]
    s2["2. (…).items"]
    s3["3. isinstance"]
    s4["4. result.setdefault"]
    s5["5. texts.items"]
    s6["6. rows.get"]
    s7["7. isinstance"]
    s8["8. result.get"]
    s9["9. isinstance"]
    s1 -. "(…).items(data not statically known)" .-> s2
    s1 -. "isinstance(texts, Mapping)" .-> s3
    s1 -. "result.setdefault(group, {...})" .-> s4
    s1 -. "texts.items(data not statically known)" .-> s5
    s1 -. "rows.get(name, (...))" .-> s6
    s1 -. "isinstance(forms, str)" .-> s7
    s1 -. "result.get(group, (...))" .-> s8
    s1 -. "isinstance(texts, str)" .-> s9
    click s1 "../modules/merge_conflicts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `known_texts` | `recorded: Iterable[Mapping \| None]` | `Mapping` | `rows[...]`, `result[...]` | `result` |
| `(…).items` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `result.setdefault` | - | - | - | - |
| `texts.items` | - | - | - | - |
| `rows.get` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `result.get` | - | - | - | - |
| `isinstance` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| known_texts | (…).items | 283 | `(semantics or {}).items(data not statically known)` |
| known_texts | isinstance | 284 | `isinstance(texts, Mapping)` |
| known_texts | result.setdefault | 285 | `result.setdefault(group, {...})` |
| known_texts | texts.items | 286 | `texts.items(data not statically known)` |
| known_texts | rows.get | 287 | `rows.get(name, (...))` |
| known_texts | isinstance | 287 | `isinstance(forms, str)` |
| known_texts | result.get | 289 | `result.get(group, (...))` |
| known_texts | isinstance | 289 | `isinstance(texts, str)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `known_texts` | `(semantics or {}).items` | 283 |
| external_call | `known_texts` | `isinstance` | 284 |
| unresolved_call | `known_texts` | `result.setdefault` | 285 |
| unresolved_call | `known_texts` | `texts.items` | 286 |
| unresolved_call | `known_texts` | `rows.get` | 287 |
| external_call | `known_texts` | `isinstance` | 287 |
| unresolved_call | `known_texts` | `result.get` | 289 |
| external_call | `known_texts` | `isinstance` | 289 |

## Behavior

This flow starts at `known_texts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

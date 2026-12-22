# uses_sync_check_options

**Entry point:** `uses_sync_check_options` (`api`)
**Source:** [sync_service](../modules/sync_service.md)
**Modules touched:** [sync_service](../modules/sync_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as uses_sync_check_options
    participant p1 as bool
    participant p2 as getattr
    participant p3 as any
    p0-->>p1: bool(getattr(...))
    p0-->>p2: getattr(args, 'check', False)
    p0-->>p3: any(...)
    p0-->>p2: getattr(args, name, None)
```

> Call sequence diagram shows 4 of 4 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 0 of 0 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 2, emitted: 2, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. uses_sync_check_options"]
    s2["2. bool"]
    s3["3. getattr"]
    s4["4. any"]
    s5["5. getattr"]
    s1 -. "bool(getattr(...))" .-> s2
    s1 -. "getattr(args, 'check', False)" .-> s3
    s1 -. "any(...)" .-> s4
    s1 -. "getattr(args, name, None)" .-> s5
    click s1 "../modules/sync_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `uses_sync_check_options` | `args: Any` | - | - | `...` |
| `bool` | - | - | - | - |
| `getattr` | - | - | - | - |
| `any` | - | - | - | - |
| `getattr` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| uses_sync_check_options | bool | 117 | `bool(getattr(...))` |
| uses_sync_check_options | getattr | 117 | `getattr(args, 'check', False)` |
| uses_sync_check_options | any | 117 | `any(...)` |
| uses_sync_check_options | getattr | 118 | `getattr(args, name, None)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `uses_sync_check_options` | `getattr` | 117 |
| external_call | `uses_sync_check_options` | `any` | 117 |
| external_call | `uses_sync_check_options` | `getattr` | 118 |

## Behavior

This flow starts at `uses_sync_check_options` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

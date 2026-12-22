# sync_check_request_from_args

**Entry point:** `sync_check_request_from_args` (`api`)
**Source:** [sync_service](../modules/sync_service.md)
**Modules touched:** [sync_service](../modules/sync_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as sync_check_request_from_args
    participant p1 as bool
    participant p2 as getattr
    participant p3 as SyncRequestError
    participant p4 as name.replace
    participant p5 as names.append
    participant p6 as ', '.join
    participant p7 as SyncCheckRequest
    participant p8 as tuple
    p0-->>p1: bool(getattr(...))
    p0-->>p2: getattr(args, 'check', False)
    p0-->>p2: getattr(args, 'diff', None)
    p0-->>p1: bool(getattr(...))
    p0-->>p2: getattr(args, 'dry_run', False)
    p0->>p3: SyncRequestError
    p0->>p3: SyncRequestError
    p0-->>p4: name.replace('_', '-')
    p0-->>p2: getattr(args, name, None)
    p0-->>p2: getattr(args, name)
    p0-->>p2: getattr(args, 'helper_preparation', None)
    p0-->>p5: names.append('--helper-preparation auto')
    p0->>p3: SyncRequestError
    p0-->>p6: ', '.join(names)
    p0->>p7: SyncCheckRequest
    p0-->>p2: getattr(args, 'src_dir', '.')
    p0-->>p2: getattr(args, 'wiki_dir', DEFAULT_WIKI_DIR)
    p0-->>p2: getattr(args, 'format', None)
    p0-->>p2: getattr(args, 'source_selection', None)
    p0-->>p8: tuple(...)
    p0-->>p2: getattr(args, 'include_tests', None)
    p0-->>p2: getattr(args, 'helper_cache_dir', None)
```

> Call sequence diagram shows 22 of 22 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 15 of 15 (0 omitted); unresolved 3 of 3 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 1, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 4, emitted: 4, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `sync_check_request_from_args` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `bool` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `bool` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SyncRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `SyncRequestError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `name.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. sync_check_request_from_args"]
    s2["2. bool"]
    s3["3. getattr"]
    s4["4. getattr"]
    s5["5. bool"]
    s6["6. getattr"]
    s7["7. SyncRequestError"]
    s8["8. SyncRequestError"]
    s9["9. name.replace"]
    s10["10. getattr"]
    s11["11. getattr"]
    s12["12. getattr"]
    s1 -. "bool(getattr(...))" .-> s2
    s1 -. "getattr(args, 'check', False)" .-> s3
    s1 -. "getattr(args, 'diff', None)" .-> s4
    s1 -. "bool(getattr(...))" .-> s5
    s1 -. "getattr(args, 'dry_run', False)" .-> s6
    s1 -->|"SyncRequestError('Use --check or combine --diff with --dry-run for a source preview. Range writes are unavailable.', exit_code=2)"| s7
    s1 -->|"SyncRequestError('--check conflicts with --dry-run', exit_code=2)"| s8
    s1 -. "name.replace('_', '-')" .-> s9
    s1 -. "getattr(args, name, None)" .-> s10
    s1 -. "getattr(args, name)" .-> s11
    s1 -. "getattr(args, 'helper_preparation', None)" .-> s12
    b0["mutation names.append"]
    s1 -. "mutation names.append" .-> b0
    click s1 "../modules/sync_service.md"
    click s7 "../modules/sync_service.md"
    click s8 "../modules/sync_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `sync_check_request_from_args` | `args: Any` | `DEFAULT_WIKI_DIR` | - | `SyncCheckRequest(...)` |
| `bool` | - | - | - | - |
| `getattr` | - | - | - | - |
| `getattr` | - | - | - | - |
| `bool` | - | - | - | - |
| `getattr` | - | - | - | - |
| `SyncRequestError` | - | - | - | - |
| `SyncRequestError` | - | - | - | - |
| `name.replace` | - | - | - | - |
| `getattr` | - | - | - | - |
| `getattr` | - | - | - | - |
| `getattr` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| sync_check_request_from_args | bool | 124 | `bool(getattr(...))` |
| sync_check_request_from_args | getattr | 124 | `getattr(args, 'check', False)` |
| sync_check_request_from_args | getattr | 125 | `getattr(args, 'diff', None)` |
| sync_check_request_from_args | bool | 126 | `bool(getattr(...))` |
| sync_check_request_from_args | getattr | 126 | `getattr(args, 'dry_run', False)` |
| sync_check_request_from_args | SyncRequestError | 128 | `SyncRequestError('Use --check or combine --diff with --dry-run for a source preview. Range writes are unavailable.', exit_code=2)` |
| sync_check_request_from_args | SyncRequestError | 133 | `SyncRequestError('--check conflicts with --dry-run', exit_code=2)` |
| sync_check_request_from_args | name.replace | 141 | `name.replace('_', '-')` |
| sync_check_request_from_args | getattr | 142 | `getattr(args, name, None)` |
| sync_check_request_from_args | getattr | 142 | `getattr(args, name)` |
| sync_check_request_from_args | getattr | 143 | `getattr(args, 'helper_preparation', None)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `names.append` | `sync_check_request_from_args` | 144 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `sync_check_request_from_args` | `getattr` | 124 |
| external_call | `sync_check_request_from_args` | `getattr` | 125 |
| external_call | `sync_check_request_from_args` | `getattr` | 126 |
| unresolved_call | `sync_check_request_from_args` | `name.replace` | 141 |
| external_call | `sync_check_request_from_args` | `getattr` | 142 |
| external_call | `sync_check_request_from_args` | `getattr` | 143 |
| step_limit | `sync_check_request_from_args` | `first 12 steps` | 0 |

## Behavior

This flow starts at `sync_check_request_from_args` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# redact_credentials

**Entry point:** `redact_credentials` (`api`)
**Source:** [redaction](../modules/redaction.md)
**Modules touched:** [redaction](../modules/redaction.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as redact_credentials
    participant p1 as apply
    participant p2 as match.group
    p0-->>p1: apply(PRIVATE_KEY_BLOCK_RE, REDACTED_CREDENTIAL)
    p0-->>p1: apply(pattern, REDACTED_CREDENTIAL)
    p0-->>p1: apply(_AUTHORIZATION_VALUE_RE, REDACTED_CREDENTIAL)
    p0-->>p1: apply(CREDENTIAL_VALUE_RE, REDACTED_CREDENTIAL)
    p0-->>p1: apply(LIKELY_SECRET_RE, _likely_secret_replacement)
    p0-->>p1: apply(_REDACTION_SENSITIVE_ASSIGNMENT_RE, _assignment_replacement)
    p0-->>p1: apply(_REDACTION_SENSITIVE_NATURAL_LANGUAGE_RE, _assignment_replacement)
    p0-->>p1: apply(_REDACTABLE_URI_USERINFO_RE, ...)
    p0-->>p2: match.group('scheme')
    p0-->>p1: apply(_REDACTABLE_PROJECTION_URI_USERINFO_RE, ...)
    p0-->>p2: match.group('prefix')
    p0-->>p2: match.group('scheme')
```

> Call sequence diagram shows 12 of 12 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 12 of 12 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 0, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 20, emitted: 10, omitted: 10. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `redact_credentials` | `available` | `partial` | `available` | `20` | `10` | `10` |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `match.group` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `apply` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `match.group` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. redact_credentials"]
    s2["2. apply"]
    s3["3. apply"]
    s4["4. apply"]
    s5["5. apply"]
    s6["6. apply"]
    s7["7. apply"]
    s8["8. apply"]
    s9["9. apply"]
    s10["10. match.group"]
    s11["11. apply"]
    s12["12. match.group"]
    s1 -. "apply(PRIVATE_KEY_BLOCK_RE, REDACTED_CREDENTIAL)" .-> s2
    s1 -. "apply(pattern, REDACTED_CREDENTIAL)" .-> s3
    s1 -. "apply(_AUTHORIZATION_VALUE_RE, REDACTED_CREDENTIAL)" .-> s4
    s1 -. "apply(CREDENTIAL_VALUE_RE, REDACTED_CREDENTIAL)" .-> s5
    s1 -. "apply(LIKELY_SECRET_RE, _likely_secret_replacement)" .-> s6
    s1 -. "apply(_REDACTION_SENSITIVE_ASSIGNMENT_RE, _assignment_replacement)" .-> s7
    s1 -. "apply(_REDACTION_SENSITIVE_NATURAL_LANGUAGE_RE, _assignment_replacement)" .-> s8
    s1 -. "apply(_REDACTABLE_URI_USERINFO_RE, ...)" .-> s9
    s1 -. "match.group('scheme')" .-> s10
    s1 -. "apply(_REDACTABLE_PROJECTION_URI_USERINFO_RE, ...)" .-> s11
    s1 -. "match.group('prefix')" .-> s12
    click s1 "../modules/redaction.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `redact_credentials` | `text: str` | `PRIVATE_KEY_BLOCK_RE`, `REDACTED_CREDENTIAL`, `COMMON_TOKEN_PATTERNS`, `REDACTED_CREDENTIAL`, `_AUTHORIZATION_VALUE_RE`, `REDACTED_CREDENTIAL`, `CREDENTIAL_VALUE_RE`, `REDACTED_CREDENTIAL` | - | `(...)` |
| `apply` | - | - | - | - |
| `apply` | - | - | - | - |
| `apply` | - | - | - | - |
| `apply` | - | - | - | - |
| `apply` | - | - | - | - |
| `apply` | - | - | - | - |
| `apply` | - | - | - | - |
| `apply` | - | - | - | - |
| `match.group` | - | - | - | - |
| `apply` | - | - | - | - |
| `match.group` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| redact_credentials | apply | 329 | `apply(PRIVATE_KEY_BLOCK_RE, REDACTED_CREDENTIAL)` |
| redact_credentials | apply | 331 | `apply(pattern, REDACTED_CREDENTIAL)` |
| redact_credentials | apply | 332 | `apply(_AUTHORIZATION_VALUE_RE, REDACTED_CREDENTIAL)` |
| redact_credentials | apply | 333 | `apply(CREDENTIAL_VALUE_RE, REDACTED_CREDENTIAL)` |
| redact_credentials | apply | 334 | `apply(LIKELY_SECRET_RE, _likely_secret_replacement)` |
| redact_credentials | apply | 335 | `apply(_REDACTION_SENSITIVE_ASSIGNMENT_RE, _assignment_replacement)` |
| redact_credentials | apply | 336 | `apply(_REDACTION_SENSITIVE_NATURAL_LANGUAGE_RE, _assignment_replacement)` |
| redact_credentials | apply | 338 | `apply(_REDACTABLE_URI_USERINFO_RE, ...)` |
| redact_credentials | match.group | 340 | `match.group('scheme')` |
| redact_credentials | apply | 342 | `apply(_REDACTABLE_PROJECTION_URI_USERINFO_RE, ...)` |
| redact_credentials | match.group | 344 | `match.group('prefix')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `redact_credentials` | `apply` | 329 |
| unresolved_call | `redact_credentials` | `apply` | 331 |
| unresolved_call | `redact_credentials` | `apply` | 332 |
| unresolved_call | `redact_credentials` | `apply` | 333 |
| unresolved_call | `redact_credentials` | `apply` | 334 |
| unresolved_call | `redact_credentials` | `apply` | 335 |
| unresolved_call | `redact_credentials` | `apply` | 336 |
| unresolved_call | `redact_credentials` | `apply` | 338 |
| unresolved_call | `redact_credentials` | `match.group` | 340 |
| unresolved_call | `redact_credentials` | `apply` | 342 |
| unresolved_call | `redact_credentials` | `match.group` | 344 |
| step_limit | `redact_credentials` | `first 12 steps` | 0 |

## Behavior

This flow starts at `redact_credentials` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

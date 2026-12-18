# validate_implementation_summary

**Entry point:** `validate_implementation_summary` (`api`)
**Source:** [implementation_summary](../modules/implementation_summary.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [implementation_summary](../modules/implementation_summary.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as validate_implementation_summary
    participant p1 as _copy
    participant p2 as _object
    participant p3 as _bool
    participant p4 as compact_line_bytes
    participant p5 as _copy_json
    participant p6 as compact_text
    participant p7 as ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)
    participant p8 as (…).encode
    participant p9 as isinstance (src/llm_wiki_engine/imple…ate_implementation_summary)
    participant p10 as tuple
    participant p11 as list
    participant p12 as isinstance (src/llm_wiki_engine/imple…ntation_summary.py:_object)
    participant p13 as type (src/llm_wiki_engine/implementation_summary.py:_bool)
    participant p14 as set
    participant p15 as ValueError (src/llm_wiki_engine/implementation_summary.py:_bool)
    participant p16 as json.loads
    participant p17 as ValueError (src/llm_wiki_engine/imple…ntation_summary.py:_object)
    participant p18 as dict
    participant p19 as type (src/llm_wiki_engine/imple…tion_summary.py:_copy_json)
    participant p20 as all
    participant p21 as sorted
    p0->>p1: _copy
    p0->>p2: _object
    p0->>p3: _bool
    p1->>p4: compact_line_bytes
    p1->>p5: _copy_json
    p4->>p6: compact_text
    p0-->>p7: ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)('implementation summary: unsupported state, reason or scope')
    p4-->>p8: (…).encode('utf-8')
    p0-->>p9: isinstance (src/llm_wiki_engine/imple…ate_implementation_summary)(row[...], (...))
    p0-->>p10: tuple(row[...])
    p0-->>p7: ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)('implementation summary: fixed limitations required')
    p0-->>p7: ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)('implementation summary: verdict requires qualified live comparison')
    p0-->>p7: ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)('implementation summary: changed syntax/docstrings require changed source bytes')
    p0-->>p7: ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)('implementation summary: unavailable cannot assert executable comparison')
    p0-->>p7: ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)('implementation summary: snapshot has no live verdict')
    p0-->>p11: list(row[...])
    p2-->>p12: isinstance (src/llm_wiki_engine/imple…ntation_summary.py:_object)(value, Mapping)
    p3-->>p13: type (src/llm_wiki_engine/implementation_summary.py:_bool)(value)
    p2-->>p14: set(value)
    p3-->>p15: ValueError (src/llm_wiki_engine/implementation_summary.py:_bool)(...)
    p2-->>p14: set(fields)
    p1-->>p16: json.loads(encoded)
    p2-->>p17: ValueError (src/llm_wiki_engine/imple…ntation_summary.py:_object)(...)
    p2-->>p18: dict(value)
    p5-->>p19: type (src/llm_wiki_engine/imple…tion_summary.py:_copy_json)(value)
    p5-->>p19: type (src/llm_wiki_engine/imple…tion_summary.py:_copy_json)(value)
    p5-->>p20: all(...)
    p5-->>p19: type (src/llm_wiki_engine/imple…tion_summary.py:_copy_json)(key)
    p5-->>p21: sorted(value)
    p5-->>p19: type (src/llm_wiki_engine/imple…tion_summary.py:_copy_json)(value)
```

> Call sequence diagram shows 30 of 35 interactions; 5 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 25 (2 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/implementation_summary.py:validate_implementation_summary` | 1 | [src/llm_wiki_engine/implementation_summary.py](../modules/implementation_summary.md) | internal | 1 |
| `src/llm_wiki_engine/canonical_json.py:compact_text` | 24 | - | external | 1 |
| `src/llm_wiki_engine/implementation_summary.py:_copy_json` | 26 | [src/llm_wiki_engine/implementation_summary.py](../modules/implementation_summary.md) | internal | 2 |
| `src/llm_wiki_engine/implementation_summary.py:_copy_json` | 26 | - | external | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 10, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 45, emitted: 45, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. validate_implementation_summary"]
    s2["2. _object"]
    s3["3. isinstance (src/llm_wiki_engine/imple…ntation_summary.py:_object)"]
    s4["4. set"]
    s5["5. set"]
    s6["6. ValueError (src/llm_wiki_engine/imple…ntation_summary.py:_object)"]
    s7["7. dict"]
    s8["8. ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)"]
    s9["9. _bool"]
    s10["10. type (src/llm_wiki_engine/implementation_summary.py:_bool)"]
    s11["11. ValueError (src/llm_wiki_engine/implementation_summary.py:_bool)"]
    s12["12. _bool"]
    s1 -->|"_object(value, SUMMARY_FIELDS, 'implementation summary')"| s2
    s2 -. "isinstance (src/llm_wiki_engine/imple…ntation_summary.py:_object)(value, Mapping)" .-> s3
    s2 -. "set(value)" .-> s4
    s2 -. "set(fields)" .-> s5
    s2 -. "ValueError (src/llm_wiki_engine/imple…ntation_summary.py:_object)(...)" .-> s6
    s2 -. "dict(value)" .-> s7
    s1 -. "ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)('implementation summary: unsupported state, reason or scope')" .-> s8
    s1 -->|"_bool(row[...], key)"| s9
    s9 -. "type (src/llm_wiki_engine/implementation_summary.py:_bool)(value)" .-> s10
    s9 -. "ValueError (src/llm_wiki_engine/implementation_summary.py:_bool)(...)" .-> s11
    s1 -->|"_bool(row[...], key)"| s12
    click s1 "../modules/implementation_summary.md"
    click s2 "../modules/implementation_summary.md"
    click s9 "../modules/implementation_summary.md"
    click s12 "../modules/implementation_summary.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `validate_implementation_summary` | `value: object` | `SUMMARY_FIELDS`, `REASONS`, `SCOPES`, `ANALYSIS_SCOPES`, `LIMITATIONS` | `row[...]` | `_copy(...)` |
| `_object` | `value`, `fields`, `label` | `Mapping` | - | `dict(...)` |
| `isinstance (src/llm_wiki_engine/imple…ntation_summary.py:_object)` | - | - | - | - |
| `set` | - | - | - | - |
| `set` | - | - | - | - |
| `ValueError (src/llm_wiki_engine/imple…ntation_summary.py:_object)` | - | - | - | - |
| `dict` | - | - | - | - |
| `ValueError (src/llm_wiki_engine/imple…ate_implementation_summary)` | - | - | - | - |
| `_bool` | `value`, `label` | - | - | `value` |
| `type (src/llm_wiki_engine/implementation_summary.py:_bool)` | - | - | - | - |
| `ValueError (src/llm_wiki_engine/implementation_summary.py:_bool)` | - | - | - | - |
| `_bool` | `value`, `label` | - | - | `value` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| validate_implementation_summary | _object | 101 | `_object(value, SUMMARY_FIELDS, 'implementation summary')` |
| _object | isinstance (src/llm_wiki_engine/imple…ntation_summary.py:_object) | 66 | `isinstance(value, Mapping)` |
| _object | set | 66 | `set(value)` |
| _object | set | 66 | `set(fields)` |
| _object | ValueError (src/llm_wiki_engine/imple…ntation_summary.py:_object) | 67 | `ValueError(...)` |
| _object | dict | 68 | `dict(value)` |
| validate_implementation_summary | ValueError (src/llm_wiki_engine/imple…ate_implementation_summary) | 108 | `ValueError('implementation summary: unsupported state, reason or scope')` |
| validate_implementation_summary | _bool | 110 | `_bool(row[...], key)` |
| _bool | type (src/llm_wiki_engine/implementation_summary.py:_bool) | 72 | `type(value)` |
| _bool | ValueError (src/llm_wiki_engine/implementation_summary.py:_bool) | 73 | `ValueError(...)` |
| validate_implementation_summary | _bool | 113 | `_bool(row[...], key)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_object` | `isinstance` | 66 |
| external_call | `_object` | `ValueError` | 67 |
| external_call | `validate_implementation_summary` | `ValueError` | 108 |
| external_call | `_bool` | `type` | 72 |
| external_call | `_bool` | `ValueError` | 73 |
| step_limit | `validate_implementation_summary` | `first 12 steps` | 0 |

## Behavior

This flow starts at `validate_implementation_summary` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

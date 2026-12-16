# bind

**Entry point:** `main` (`process`)
**Source:** [bind](../modules/bind.md)
**Modules touched:** [bind](../modules/bind.md), [validation](../modules/validation.md)

**Related modules:** [validation](../modules/validation.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _request
    participant p2 as _resolve
    participant p3 as _require
    participant p4 as _sha
    participant p5 as require_portable_relative_path
    participant p6 as _default_path_error
    participant p7 as _check_path_collision
    participant p8 as require_portable_path_component
    participant p9 as _git
    participant p10 as Request
    participant p11 as Incomplete
    participant p12 as _syntax_key
    participant p13 as _known_syntax
    participant p14 as _remember_syntax
    participant p15 as SharedValidationError
    participant p16 as portable_path_key
    participant p17 as os.environ.pop
    participant p18 as outputs.update
    participant p19 as tempfile.TemporaryDirectory
    participant p20 as Path (integrations/wiki-integrity/drift/bind.py:main)
    participant p21 as str (integrations/wiki-integrity/drift/bind.py:main)
    participant p22 as print
    participant p23 as Path(…).open
    participant p24 as outputs.items
    participant p25 as sys.path.insert
    participant p26 as str (integrations/wiki-integrity/drift/bind.py:_request)
    participant p27 as Path(…).resolve
    participant p28 as Path (integrations/wiki-integrity/drift/bind.py:_request)
    p0->>p1: _request
    p0->>p2: _resolve
    p1->>p3: _require
    p1->>p4: _sha
    p1->>p5: require_portable_relative_path
    p5->>p6: _default_path_error
    p5->>p7: _check_path_collision
    p5->>p8: require_portable_path_component
    p2->>p9: _git
    p1->>p10: Request
    p3->>p11: Incomplete
    p5->>p12: _syntax_key
    p5->>p13: _known_syntax
    p5->>p14: _remember_syntax
    p6->>p15: SharedValidationError
    p7->>p16: portable_path_key
    p0-->>p17: os.environ.pop('FETCH_TOKEN', '')
    p0-->>p18: outputs.update(_resolve(...))
    p0-->>p19: tempfile.TemporaryDirectory(dir=os.environ[...])
    p0-->>p20: Path (integrations/wiki-integrity/drift/bind.py:main)(scratch)
    p0-->>p21: str (integrations/wiki-integrity/drift/bind.py:main)(exc)
    p0-->>p22: print(...)
    p0-->>p23: Path(…).open('a', encoding='utf-8')
    p0-->>p20: Path (integrations/wiki-integrity/drift/bind.py:main)(os.environ[...])
    p0-->>p24: outputs.items
    p0-->>p22: print(..., file=output)
    p1-->>p25: sys.path.insert(0, str(...))
    p1-->>p26: str (integrations/wiki-integrity/drift/bind.py:_request)(...)
    p1-->>p27: Path(…).resolve
    p1-->>p28: Path (integrations/wiki-integrity/drift/bind.py:_request)(__file__)
```

> Call sequence diagram shows 30 of 130 interactions; 100 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 37 (27 omitted); unresolved 4 of 37 (33 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `integrations/wiki-integrity/drift/bind.py:_sha` | 6 | [integrations/wiki-integrity/drift/bind.py](../modules/bind.md) | internal | 1 |
| `integrations/wiki-integrity/drift/bind.py:_sha` | 6 | - | external | 1 |
| `integrations/wiki-integrity/drift/bind.py:_sha` | 6 | - | unresolved | 1 |
| `integrations/wiki-integrity/drift/bind.py:_request` | 3 | [integrations/wiki-integrity/drift/bind.py](../modules/bind.md) | internal | 12 |
| `src/llm_wiki_engine/validation.py:require_portable_relative_path` | 15 | - | external | 4 |
| `src/llm_wiki_engine/validation.py:require_portable_relative_path` | 15 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 7 |
| `src/llm_wiki_engine/validation.py:_syntax_key` | 22 | - | external | 6 |
| `src/llm_wiki_engine/validation.py:_known_syntax` | 29 | - | unresolved | 2 |
> Omission summary shows 8 of 25 groups; 17 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 57; effect analysis evaluated: 45, partial: 2, unavailable: 10. Counts include steps omitted from the displayed trace.

Collector observations for 47 source steps with known totals: observed: 220, emitted: 209, omitted: 11. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `14` | `14` | `0` |
| `os.environ.pop` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_request` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_require` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `Incomplete` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_sha` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_require` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_require` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `sys.path.insert` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (integrations/wiki-integrity/drift/bind.py:_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. os.environ.pop"]
    s3["3. _request"]
    s4["4. _require"]
    s5["5. Incomplete"]
    s6["6. _sha"]
    s7["7. _require"]
    s8["8. re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)"]
    s9["9. value.strip"]
    s10["10. _require"]
    s11["11. sys.path.insert"]
    s12["12. str (integrations/wiki-integrity/drift/bind.py:_request)"]
    s1 -. "os.environ.pop('FETCH_TOKEN', '')" .-> s2
    s1 -->|"_request(data not statically known)"| s3
    s3 -->|"_require(..., 'Use the reviewed provider at its full commit SHA.', 'untrusted-provider')"| s4
    s4 -->|"Incomplete(reason, code)"| s5
    s3 -->|"_sha(env[...])"| s6
    s6 -->|"_require(..., 'Invalid commit identity.')"| s7
    s6 -. "re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)('[0-9a-f]{40}', value)" .-> s8
    s6 -. "value.strip('0')" .-> s9
    s3 -->|"_require(..., 'Only advisory mode is supported.')"| s10
    s3 -. "sys.path.insert(0, str(...))" .-> s11
    s3 -. "str (integrations/wiki-integrity/drift/bind.py:_request)(...)" .-> s12
    b0["environment_write os.environ.pop"]
    s1 -. "environment_write os.environ.pop" .-> b0
    b1["environment_read os.environ[...]"]
    s1 -. "environment_read os.environ[...]" .-> b1
    b2["mutation outputs.update"]
    s1 -. "mutation outputs.update" .-> b2
    b3["output print"]
    s1 -. "output print" .-> b3
    b4["output print"]
    s1 -. "output print" .-> b4
    b5["mutation sys.path.insert"]
    s3 -. "mutation sys.path.insert" .-> b5
    click s1 "../modules/bind.md"
    click s3 "../modules/bind.md"
    click s4 "../modules/bind.md"
    click s5 "../modules/bind.md"
    click s6 "../modules/bind.md"
    click s7 "../modules/bind.md"
    click s10 "../modules/bind.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `os`, `Incomplete`, `subprocess` | `outputs[...]`, `outputs[...]`, `outputs[...]`, `outputs[...]`, `outputs[...]` | `2` |
| `os.environ.pop` | - | - | - | - |
| `_request` | - | `os` | - | `Request(...)`, `Request(...)` |
| `_require` | `condition: object`, `reason: str`, `code: str` | - | - | - |
| `Incomplete` | - | - | - | - |
| `_sha` | `value: str` | - | - | `value` |
| `_require` | `condition: object`, `reason: str`, `code: str` | - | - | - |
| `re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)` | - | - | - | - |
| `value.strip` | - | - | - | - |
| `_require` | `condition: object`, `reason: str`, `code: str` | - | - | - |
| `sys.path.insert` | - | - | - | - |
| `str (integrations/wiki-integrity/drift/bind.py:_request)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | os.environ.pop | 157 | `os.environ.pop('FETCH_TOKEN', '')` |
| main | _request | 160 | `_request(data not statically known)` |
| _request | _require | 44 | `_require(..., 'Use the reviewed provider at its full commit SHA.', 'untrusted-provider')` |
| _require | Incomplete | 24 | `Incomplete(reason, code)` |
| _request | _sha | 46 | `_sha(env[...])` |
| _sha | _require | 28 | `_require(..., 'Invalid commit identity.')` |
| _sha | re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha) | 28 | `re.fullmatch('[0-9a-f]{40}', value)` |
| _sha | value.strip | 28 | `value.strip('0')` |
| _request | _require | 49 | `_require(..., 'Only advisory mode is supported.')` |
| _request | sys.path.insert | 51 | `sys.path.insert(0, str(...))` |
| _request | str (integrations/wiki-integrity/drift/bind.py:_request) | 51 | `str(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| environment_write | `os.environ.pop` | `main` | 157 |
| environment_read | `os.environ[...]` | `main` | 162 |
| mutation | `outputs.update` | `main` | 163 |
| output | `print` | `main` | 176 |
| output | `print` | `main` | 179 |
| mutation | `sys.path.insert` | `_request` | 51 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_sha` | `re.fullmatch` | 28 |
| unresolved_call | `_sha` | `value.strip` | 28 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

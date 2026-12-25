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
    participant p3 as _analyze
    participant p4 as _outputs
    participant p5 as _require
    participant p6 as _git
    participant p7 as _sha
    participant p8 as _install
    participant p9 as require_portable_relative_path
    participant p10 as _repository
    participant p11 as _delivery_receipt
    participant p12 as _default_path_error
    participant p13 as _read_bounded
    participant p14 as _check_path_collision
    participant p15 as require_portable_path_component
    participant p16 as child_environment
    participant p17 as Incomplete
    participant p18 as _run
    participant p19 as _event_document
    participant p20 as Request
    participant p21 as _syntax_key
    participant p22 as _known_syntax
    participant p23 as _remember_syntax
    participant p24 as SharedValidationError
    participant p25 as portable_path_key
    participant p26 as os.environ.pop
    participant p27 as repository.mkdir
    participant p28 as monotonic (integrations/wiki-integrity/drift/bind.py:main)
    participant p29 as tempfile.TemporaryDirectory
    participant p30 as Path (integrations/wiki-integrity/drift/bind.py:main)
    p0->>p1: _request
    p0->>p2: _resolve
    p0->>p3: _analyze
    p0->>p4: _outputs
    p1->>p5: _require
    p2->>p6: _git
    p1->>p7: _sha
    p3->>p8: _install
    p1->>p9: require_portable_relative_path
    p1->>p10: _repository
    p3->>p11: _delivery_receipt
    p9->>p12: _default_path_error
    p11->>p13: _read_bounded
    p9->>p14: _check_path_collision
    p9->>p15: require_portable_path_component
    p3->>p16: child_environment
    p3->>p17: Incomplete
    p3->>p18: _run
    p1->>p19: _event_document
    p1->>p20: Request
    p9->>p21: _syntax_key
    p9->>p22: _known_syntax
    p9->>p23: _remember_syntax
    p12->>p24: SharedValidationError
    p14->>p25: portable_path_key
    p0-->>p26: os.environ.pop('FETCH_TOKEN', '')
    p0-->>p27: repository.mkdir
    p0-->>p28: monotonic (integrations/wiki-integrity/drift/bind.py:main)
    p0-->>p29: tempfile.TemporaryDirectory(dir=os.environ[...])
    p0-->>p30: Path (integrations/wiki-integrity/drift/bind.py:main)(scratch)
```

> Call sequence diagram shows 30 of 253 interactions; 223 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 85 (81 omitted); unresolved 1 of 80 (79 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `integrations/wiki-integrity/drift/bind.py:_require` | 5 | [integrations/wiki-integrity/drift/bind.py](../modules/bind.md) | internal | 1 |
| `integrations/wiki-integrity/drift/bind.py:_sha` | 7 | [integrations/wiki-integrity/drift/bind.py](../modules/bind.md) | internal | 1 |
| `integrations/wiki-integrity/drift/bind.py:_sha` | 7 | - | external | 2 |
| `integrations/wiki-integrity/drift/bind.py:_sha` | 7 | - | unresolved | 1 |
| `integrations/wiki-integrity/drift/bind.py:_request` | 4 | [integrations/wiki-integrity/drift/bind.py](../modules/bind.md) | internal | 15 |
| `integrations/wiki-integrity/drift/bind.py:_request` | 4 | - | external | 7 |
| `src/llm_wiki_engine/validation.py:require_portable_relative_path` | 15 | - | external | 4 |
| `src/llm_wiki_engine/validation.py:require_portable_relative_path` | 15 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 7 |
> Omission summary shows 8 of 52 groups; 44 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 89; effect analysis evaluated: 75, partial: 2, unavailable: 12. Counts include steps omitted from the displayed trace.

Collector observations for 77 source steps with known totals: observed: 356, emitted: 345, omitted: 11. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `17` | `17` | `0` |
| `os.environ.pop` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `monotonic (integrations/wiki-integrity/drift/bind.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_request` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_require` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `Incomplete` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_sha` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_require` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (integrations/wiki-integrity/drift/bind.py:_sha)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_require` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. os.environ.pop"]
    s3["3. monotonic (integrations/wiki-integrity/drift/bind.py:main)"]
    s4["4. _request"]
    s5["5. _require"]
    s6["6. Incomplete"]
    s7["7. _sha"]
    s8["8. _require"]
    s9["9. isinstance (integrations/wiki-integrity/drift/bind.py:_sha)"]
    s10["10. re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)"]
    s11["11. value.strip"]
    s12["12. _require"]
    s1 -. "os.environ.pop('FETCH_TOKEN', '')" .-> s2
    s1 -. "monotonic (integrations/wiki-integrity/drift/bind.py:main)(data not statically known)" .-> s3
    s1 -->|"_request(data not statically known)"| s4
    s4 -->|"_require(..., 'Use the reviewed provider at its full commit SHA.', 'untrusted-provider')"| s5
    s5 -->|"Incomplete(reason, code)"| s6
    s4 -->|"_sha(env[...])"| s7
    s7 -->|"_require(..., 'Invalid commit identity.')"| s8
    s7 -. "isinstance (integrations/wiki-integrity/drift/bind.py:_sha)(value, str)" .-> s9
    s7 -. "re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)('[0-9a-f]{40}', value)" .-> s10
    s7 -. "value.strip('0')" .-> s11
    s4 -->|"_require(..., 'Only advisory mode is supported.')"| s12
    b0["environment_write os.environ.pop"]
    s1 -. "environment_write os.environ.pop" .-> b0
    b1["environment_read os.environ[...]"]
    s1 -. "environment_read os.environ[...]" .-> b1
    b2["mutation outputs.update"]
    s1 -. "mutation outputs.update" .-> b2
    b3["filesystem_write path.unlink"]
    s1 -. "filesystem_write path.unlink" .-> b3
    b4["filesystem_write path.parent.rmdir"]
    s1 -. "filesystem_write path.parent.rmdir" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b6
    b7["mutation sys.path.insert"]
    s4 -. "mutation sys.path.insert" .-> b7
    click s1 "../modules/bind.md"
    click s4 "../modules/bind.md"
    click s5 "../modules/bind.md"
    click s6 "../modules/bind.md"
    click s7 "../modules/bind.md"
    click s8 "../modules/bind.md"
    click s12 "../modules/bind.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
    class b7 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `JOB_SECONDS`, `os`, `Incomplete`, `subprocess` | `outputs[...]`, `outputs[...]`, `outputs[...]`, `outputs[...]` | `status`, `2` |
| `os.environ.pop` | - | - | - | - |
| `monotonic (integrations/wiki-integrity/drift/bind.py:main)` | - | - | - | - |
| `_request` | - | `os`, `PROVIDER`, `EVENT_BYTES`, `EVENT_BYTES` | - | `Request(...)`, `Request(...)` |
| `_require` | `condition: object`, `reason: str`, `code: str` | - | - | - |
| `Incomplete` | - | - | - | - |
| `_sha` | `value: str` | - | - | `value` |
| `_require` | `condition: object`, `reason: str`, `code: str` | - | - | - |
| `isinstance (integrations/wiki-integrity/drift/bind.py:_sha)` | - | - | - | - |
| `re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha)` | - | - | - | - |
| `value.strip` | - | - | - | - |
| `_require` | `condition: object`, `reason: str`, `code: str` | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | os.environ.pop | 369 | `os.environ.pop('FETCH_TOKEN', '')` |
| main | monotonic (integrations/wiki-integrity/drift/bind.py:main) | 372 | `monotonic(data not statically known)` |
| main | _request | 374 | `_request(data not statically known)` |
| _request | _require | 109 | `_require(..., 'Use the reviewed provider at its full commit SHA.', 'untrusted-provider')` |
| _require | Incomplete | 39 | `Incomplete(reason, code)` |
| _request | _sha | 111 | `_sha(env[...])` |
| _sha | _require | 70 | `_require(..., 'Invalid commit identity.')` |
| _sha | isinstance (integrations/wiki-integrity/drift/bind.py:_sha) | 70 | `isinstance(value, str)` |
| _sha | re.fullmatch (integrations/wiki-integrity/drift/bind.py:_sha) | 70 | `re.fullmatch('[0-9a-f]{40}', value)` |
| _sha | value.strip | 71 | `value.strip('0')` |
| _request | _require | 114 | `_require(..., 'Only advisory mode is supported.')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| environment_write | `os.environ.pop` | `main` | 369 |
| environment_read | `os.environ[...]` | `main` | 376 |
| mutation | `outputs.update` | `main` | 379 |
| filesystem_write | `path.unlink` | `main` | 397 |
| filesystem_write | `path.parent.rmdir` | `main` | 398 |
| output | `print` | `main` | 399 |
| environment_read | `os.environ.get` | `main` | 400 |
| mutation | `sys.path.insert` | `_request` | 116 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `monotonic` | 372 |
| external_call | `_sha` | `isinstance` | 70 |
| external_call | `_sha` | `re.fullmatch` | 70 |
| unresolved_call | `_sha` | `value.strip` | 71 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

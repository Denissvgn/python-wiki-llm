# run

**Entry point:** `__main__` (`process`)
**Source:** [run](../modules/run.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [checkout](../modules/checkout.md), [filesystem_guard](../modules/filesystem_guard.md), [io](../modules/io.md), and 11 more

**Complete modules touched:**

- [canonical_json](../modules/canonical_json.md)
- [checkout](../modules/checkout.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [io](../modules/io.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [publication_candidate](../modules/publication_candidate.md)
- [publication_config](../modules/publication_config.md)
- [publication_contracts](../modules/publication_contracts.md)
- [publication_delivery](../modules/publication_delivery.md)
- [publication_impact](../modules/publication_impact.md)
- [run](../modules/run.md)
- [source_selection](../modules/source_selection.md)
- [validation](../modules/validation.md)

**Related modules:** [checkout](../modules/checkout.md), [knowledge_evidence](../modules/knowledge_evidence.md), [publication_candidate](../modules/publication_candidate.md), [publication_impact](../modules/publication_impact.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as __main__
    participant p1 as run
    participant p2 as verified_checkout
    participant p3 as verified_target
    participant p4 as accepted_inputs
    participant p5 as read_publication_document
    participant p6 as retain
    participant p7 as validate_publication_receipt
    participant p8 as _repository
    participant p9 as publication_path
    participant p10 as _clean
    participant p11 as _verify_target_blobs
    participant p12 as publication_control_overlap
    participant p13 as committed_blob
    participant p14 as _consumer_root
    participant p15 as _read_tree
    participant p16 as _relative_path
    participant p17 as _json_tree
    participant p18 as _check_path
    participant p19 as read_guarded
    participant p20 as hash_json
    participant p21 as validate_publication_basis
    participant p22 as validate_publication_report
    participant p23 as _hash_map
    participant p24 as _validate_review
    participant p25 as _proposal
    participant p26 as _absolute_path
    participant p27 as _validate_range
    participant p28 as _guard
    participant p29 as str (integrations/wiki-candidate/run.py:__main__)
    participant p30 as (…).write_text (integrations/wiki-candidate/run.py:__main__)
    p0->>p1: run
    p1->>p2: verified_checkout
    p1->>p3: verified_target
    p1->>p4: accepted_inputs
    p1->>p5: read_publication_document
    p1->>p6: retain
    p6->>p7: validate_publication_receipt
    p2->>p8: _repository
    p2->>p9: publication_path
    p2->>p10: _clean
    p3->>p11: _verify_target_blobs
    p2->>p12: publication_control_overlap
    p4->>p13: committed_blob
    p9->>p14: _consumer_root
    p11->>p15: _read_tree
    p9->>p16: _relative_path
    p7->>p17: _json_tree
    p9->>p18: _check_path
    p11->>p19: read_guarded
    p7->>p20: hash_json
    p7->>p21: validate_publication_basis
    p7->>p22: validate_publication_report
    p7->>p23: _hash_map
    p7->>p24: _validate_review
    p7->>p25: _proposal
    p15->>p26: _absolute_path
    p19->>p27: _validate_range
    p21->>p28: _guard
    p0-->>p29: str (integrations/wiki-candidate/run.py:__main__)(exc)
    p0-->>p30: (…).write_text (integrations/wiki-candidate/run.py:__main__)(..., encoding='utf-8')
```

> Call sequence diagram shows 30 of 696 interactions; 666 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 321 (320 omitted); unresolved 1 of 179 (178 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `integrations/wiki-candidate/run.py:run` | 2 | - | external | 30 |
| `integrations/wiki-candidate/run.py:run` | 2 | [integrations/wiki-candidate/run.py](../modules/run.md) | internal | 11 |
| `integrations/wiki-candidate/run.py:action_input` | 8 | - | external | 2 |
| `integrations/wiki-candidate/run.py:action_input` | 8 | - | unresolved | 2 |
| `integrations/wiki-candidate/checkout.py:verified_checkout` | 22 | - | unresolved | 4 |
| `integrations/wiki-candidate/checkout.py:_repository` | 24 | - | unresolved | 2 |
| `integrations/wiki-candidate/checkout.py:_repository` | 24 | - | external | 2 |
| `integrations/wiki-candidate/checkout.py:_repository` | 24 | [integrations/wiki-candidate/checkout.py](../modules/checkout.md) | internal | 1 |
> Omission summary shows 8 of 141 groups; 133 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 197; effect analysis evaluated: 157, partial: 8, unavailable: 32. Counts include steps omitted from the displayed trace.

Collector observations for 165 source steps with known totals: observed: 787, emitted: 748, omitted: 39. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `__main__` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `run` | `available` | `partial` | `available` | `33` | `19` | `14` |
| `sys.path.insert` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (integrations/wiki-candidate/run.py:run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (integrations/wiki-candidate/run.py:run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (integrations/wiki-candidate/run.py:run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (integrations/wiki-candidate/run.py:run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `action_input` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `os.environ.get (integrations/wiki-candidate/run.py:action_input)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `name.upper().replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `name.upper` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ValueError (integrations/wiki-candidate/run.py:action_input)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. __main__"]
    s2["2. run"]
    s3["3. sys.path.insert"]
    s4["4. str (integrations/wiki-candidate/run.py:run)"]
    s5["5. Path (integrations/wiki-candidate/run.py:run)"]
    s6["6. Path (integrations/wiki-candidate/run.py:run)"]
    s7["7. str (integrations/wiki-candidate/run.py:run)"]
    s8["8. action_input"]
    s9["9. os.environ.get (integrations/wiki-candidate/run.py:action_input)"]
    s10["10. name.upper().replace"]
    s11["11. name.upper"]
    s12["12. ValueError (integrations/wiki-candidate/run.py:action_input)"]
    s1 -->|"run(sys.argv[...])"| s2
    s2 -. "sys.path.insert(0, str(...))" .-> s3
    s2 -. "str (integrations/wiki-candidate/run.py:run)(ACTION)" .-> s4
    s2 -. "Path (integrations/wiki-candidate/run.py:run)(os.environ[...])" .-> s5
    s2 -. "Path (integrations/wiki-candidate/run.py:run)(os.environ[...])" .-> s6
    s2 -. "str (integrations/wiki-candidate/run.py:run)(helpers)" .-> s7
    s2 -->|"action_input('config', '.llm-wiki/publication.json')"| s8
    s8 -. "os.environ.get (integrations/wiki-candidate/run.py:action_input)(..., default)" .-> s9
    s8 -. "name.upper().replace('-', '_')" .-> s10
    s8 -. "name.upper(data not statically known)" .-> s11
    s8 -. "ValueError (integrations/wiki-candidate/run.py:action_input)(...)" .-> s12
    b0["mutation sys.path.insert"]
    s2 -. "mutation sys.path.insert" .-> b0
    b1["environment_read os.environ[...]"]
    s2 -. "environment_read os.environ[...]" .-> b1
    b2["environment_read os.environ[...]"]
    s2 -. "environment_read os.environ[...]" .-> b2
    b3["environment_write os.environ[...]"]
    s2 -. "environment_write os.environ[...]" .-> b3
    b4["process subprocess.run"]
    s2 -. "process subprocess.run" .-> b4
    b5["mutation common.append"]
    s2 -. "mutation common.append" .-> b5
    b6["mutation common.append"]
    s2 -. "mutation common.append" .-> b6
    b7["mutation common.extend"]
    s2 -. "mutation common.extend" .-> b7
    click s1 "../modules/run.md"
    click s2 "../modules/run.md"
    click s8 "../modules/run.md"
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
| `__main__` | - | - | - | - |
| `run` | `mode: str` | `ACTION`, `os`, `os`, `ACCEPTED`, `sys`, `ACTION`, `os`, `os` | `os.environ[...]` | `none` |
| `sys.path.insert` | - | - | - | - |
| `str (integrations/wiki-candidate/run.py:run)` | - | - | - | - |
| `Path (integrations/wiki-candidate/run.py:run)` | - | - | - | - |
| `Path (integrations/wiki-candidate/run.py:run)` | - | - | - | - |
| `str (integrations/wiki-candidate/run.py:run)` | - | - | - | - |
| `action_input` | `name: str`, `default: str` | - | - | `value` |
| `os.environ.get (integrations/wiki-candidate/run.py:action_input)` | - | - | - | - |
| `name.upper().replace` | - | - | - | - |
| `name.upper` | - | - | - | - |
| `ValueError (integrations/wiki-candidate/run.py:action_input)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| __main__ | run | 192 | `run(sys.argv[...])` |
| run | sys.path.insert | 94 | `sys.path.insert(0, str(...))` |
| run | str (integrations/wiki-candidate/run.py:run) | 94 | `str(ACTION)` |
| run | Path (integrations/wiki-candidate/run.py:run) | 97 | `Path(os.environ[...])` |
| run | Path (integrations/wiki-candidate/run.py:run) | 98 | `Path(os.environ[...])` |
| run | str (integrations/wiki-candidate/run.py:run) | 101 | `str(helpers)` |
| run | action_input | 102 | `action_input('config', '.llm-wiki/publication.json')` |
| action_input | os.environ.get (integrations/wiki-candidate/run.py:action_input) | 21 | `os.environ.get(..., default)` |
| action_input | name.upper().replace | 21 | `name.upper().replace('-', '_')` |
| action_input | name.upper | 21 | `name.upper(data not statically known)` |
| action_input | ValueError (integrations/wiki-candidate/run.py:action_input) | 23 | `ValueError(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `sys.path.insert` | `run` | 94 |
| environment_read | `os.environ[...]` | `run` | 97 |
| environment_read | `os.environ[...]` | `run` | 98 |
| environment_write | `os.environ[...]` | `run` | 101 |
| process | `subprocess.run` | `run` | 114 |
| mutation | `common.append` | `run` | 126 |
| mutation | `common.append` | `run` | 128 |
| mutation | `common.extend` | `run` | 129 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `action_input` | `os.environ.get` | 21 |
| unresolved_call | `action_input` | `name.upper().replace` | 21 |
| unresolved_call | `action_input` | `name.upper` | 21 |
| external_call | `action_input` | `ValueError` | 23 |
| step_limit | `__main__` | `first 12 steps` | 0 |
| truncated_flow | `__main__` | `depth limit` | 0 |

## Behavior

This flow starts at `__main__` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

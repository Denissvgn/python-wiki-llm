# deliver

**Entry point:** `main` (`process`)
**Source:** [deliver](../modules/deliver.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [deliver](../modules/deliver.md), [drift_action](../modules/drift_action.md), [drift_render](../modules/drift_render.md), and 4 more

**Complete modules touched:**

- [canonical_json](../modules/canonical_json.md)
- [deliver](../modules/deliver.md)
- [drift_action](../modules/drift_action.md)
- [drift_render](../modules/drift_render.md)
- [drift_report](../modules/drift_report.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [redaction](../modules/redaction.md)
- [validation](../modules/validation.md)

**Related modules:** [drift_action](../modules/drift_action.md), [drift_render](../modules/drift_render.md), [drift_report](../modules/drift_report.md), [llm_wiki_cli___init__](../modules/llm_wiki_cli___init__.md), and 1 more

**Complete related modules:**

- [drift_action](../modules/drift_action.md)
- [drift_render](../modules/drift_render.md)
- [drift_report](../modules/drift_report.md)
- [llm_wiki_cli___init__](../modules/llm_wiki_cli___init__.md)
- [llm_wiki_engine___init__](../modules/llm_wiki_engine___init__.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _installed_provider
    participant p2 as _prepare_helpers
    participant p3 as _deliver
    participant p4 as _capture
    participant p5 as _write_outputs
    participant p6 as _safe_report
    participant p7 as _helper_languages
    participant p8 as _quiet
    participant p9 as _toolchain_paths
    participant p10 as _validate
    participant p11 as render_drift_reports
    participant p12 as validate_drift_report
    participant p13 as _redacted_report
    participant p14 as delivery_id
    participant p15 as _portable_path
    participant p16 as _remaining
    participant p17 as _annotations
    participant p18 as _markdown
    participant p19 as hash_json
    participant p20 as require_portable_relative_path
    participant p21 as _fields
    participant p22 as _detail_rows
    participant p23 as _rules
    participant p24 as _count
    participant p25 as _redact_fields
    participant p26 as build_drift_report
    participant p27 as DriftDeliveryError
    participant p28 as _outputs
    participant p29 as argparse.ArgumentParser
    participant p30 as parser.add_argument
    p0->>p1: _installed_provider
    p0->>p2: _prepare_helpers
    p0->>p3: _deliver
    p0->>p4: _capture
    p0->>p5: _write_outputs
    p3->>p6: _safe_report
    p2->>p7: _helper_languages
    p2->>p8: _quiet
    p2->>p9: _toolchain_paths
    p6->>p10: _validate
    p6->>p11: render_drift_reports
    p10->>p12: validate_drift_report
    p11->>p13: _redacted_report
    p10->>p14: delivery_id
    p11->>p15: _portable_path
    p4->>p16: _remaining
    p11->>p17: _annotations
    p11->>p18: _markdown
    p14->>p19: hash_json
    p15->>p20: require_portable_relative_path
    p12->>p21: _fields
    p18->>p22: _detail_rows
    p12->>p23: _rules
    p12->>p24: _count
    p13->>p25: _redact_fields
    p12->>p26: build_drift_report
    p1->>p27: DriftDeliveryError
    p3->>p28: _outputs
    p0-->>p29: argparse.ArgumentParser(allow_abbrev=False)
    p0-->>p30: parser.add_argument(..., required=True)
```

> Call sequence diagram shows 30 of 365 interactions; 335 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 135 (134 omitted); unresolved 1 of 117 (116 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `integrations/wiki-integrity/drift/deliver.py:main` | 1 | - | unresolved | 8 |
| `integrations/wiki-integrity/drift/deliver.py:main` | 1 | - | external | 6 |
| `integrations/wiki-integrity/drift/deliver.py:_installed_provider` | 13 | - | unresolved | 3 |
| `integrations/wiki-integrity/drift/deliver.py:_installed_provider` | 13 | - | external | 3 |
| `integrations/wiki-integrity/drift/deliver.py:_prepare_helpers` | 21 | - | unresolved | 5 |
| `integrations/wiki-integrity/drift/deliver.py:_prepare_helpers` | 21 | - | external | 15 |
| `integrations/wiki-integrity/drift/deliver.py:_helper_languages` | 26 | - | external | 1 |
| `integrations/wiki-integrity/drift/deliver.py:_helper_languages` | 26 | - | unresolved | 6 |
> Omission summary shows 8 of 82 groups; 74 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 114; effect analysis evaluated: 93, partial: 10, unavailable: 11. Counts include steps omitted from the displayed trace.

Collector observations for 103 source steps with known totals: observed: 531, emitted: 484, omitted: 47. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `18` | `17` | `1` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `vars` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `arguments.pop` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `arguments.pop` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. parser.add_argument"]
    s4["4. parser.add_argument"]
    s5["5. vars"]
    s6["6. parser.parse_args"]
    s7["7. Path (integrations/wiki-integrity/drift/deliver.py:main)"]
    s8["8. arguments.pop"]
    s9["9. arguments.pop"]
    s10["10. Path (integrations/wiki-integrity/drift/deliver.py:main)"]
    s11["11. Path (integrations/wiki-integrity/drift/deliver.py:main)"]
    s12["12. Path (integrations/wiki-integrity/drift/deliver.py:main)"]
    s1 -. "argparse.ArgumentParser(allow_abbrev=False)" .-> s2
    s1 -. "parser.add_argument(..., required=True)" .-> s3
    s1 -. "parser.add_argument('--deadline', type=float, required=True)" .-> s4
    s1 -. "vars(parser.parse_args(...))" .-> s5
    s1 -. "parser.parse_args(data not statically known)" .-> s6
    s1 -. "Path (integrations/wiki-integrity/drift/deliver.py:main)(arguments.pop(...))" .-> s7
    s1 -. "arguments.pop('repo')" .-> s8
    s1 -. "arguments.pop('deadline')" .-> s9
    s1 -. "Path (integrations/wiki-integrity/drift/deliver.py:main)(os.environ[...])" .-> s10
    s1 -. "Path (integrations/wiki-integrity/drift/deliver.py:main)(os.environ[...])" .-> s11
    s1 -. "Path (integrations/wiki-integrity/drift/deliver.py:main)(os.environ[...])" .-> s12
    b0["mutation arguments.pop"]
    s1 -. "mutation arguments.pop" .-> b0
    b1["mutation arguments.pop"]
    s1 -. "mutation arguments.pop" .-> b1
    b2["environment_read os.environ[...]"]
    s1 -. "environment_read os.environ[...]" .-> b2
    b3["environment_read os.environ[...]"]
    s1 -. "environment_read os.environ[...]" .-> b3
    b4["environment_read os.environ[...]"]
    s1 -. "environment_read os.environ[...]" .-> b4
    b5["environment_read os.environ[...]"]
    s1 -. "environment_read os.environ[...]" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    click s1 "../modules/deliver.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `os`, `os`, `os`, `os`, `os`, `sys`, `MAX_REPORT_BYTES`, `DriftDeliveryError` | - | `_deliver(...)`, `2` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `vars` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | - | - | - | - |
| `arguments.pop` | - | - | - | - |
| `arguments.pop` | - | - | - | - |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | - | - | - | - |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | - | - | - | - |
| `Path (integrations/wiki-integrity/drift/deliver.py:main)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 281 | `argparse.ArgumentParser(allow_abbrev=False)` |
| main | parser.add_argument | 284 | `parser.add_argument(..., required=True)` |
| main | parser.add_argument | 285 | `parser.add_argument('--deadline', type=float, required=True)` |
| main | vars | 286 | `vars(parser.parse_args(...))` |
| main | parser.parse_args | 286 | `parser.parse_args(data not statically known)` |
| main | Path (integrations/wiki-integrity/drift/deliver.py:main) | 287 | `Path(arguments.pop(...))` |
| main | arguments.pop | 287 | `arguments.pop('repo')` |
| main | arguments.pop | 288 | `arguments.pop('deadline')` |
| main | Path (integrations/wiki-integrity/drift/deliver.py:main) | 289 | `Path(os.environ[...])` |
| main | Path (integrations/wiki-integrity/drift/deliver.py:main) | 290 | `Path(os.environ[...])` |
| main | Path (integrations/wiki-integrity/drift/deliver.py:main) | 291 | `Path(os.environ[...])` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `arguments.pop` | `main` | 287 |
| mutation | `arguments.pop` | `main` | 288 |
| environment_read | `os.environ[...]` | `main` | 289 |
| environment_read | `os.environ[...]` | `main` | 290 |
| environment_read | `os.environ[...]` | `main` | 291 |
| environment_read | `os.environ[...]` | `main` | 292 |
| output | `print` | `main` | 308 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 281 |
| unresolved_call | `main` | `parser.add_argument` | 284 |
| unresolved_call | `main` | `parser.add_argument` | 285 |
| external_call | `main` | `vars` | 286 |
| unresolved_call | `main` | `parser.parse_args` | 286 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

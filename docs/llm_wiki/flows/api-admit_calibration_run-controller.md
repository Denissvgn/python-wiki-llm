# admit_calibration_run

**Entry point:** `admit_calibration_run` (`api`)
**Source:** [controller](../modules/controller.md)
**Modules touched:** [broker](../modules/broker.md), [calibration_contracts](../modules/calibration_contracts.md), [canonical_json](../modules/canonical_json.md), [controller](../modules/controller.md), and 5 more

**Complete modules touched:**

- [broker](../modules/broker.md)
- [calibration_contracts](../modules/calibration_contracts.md)
- [canonical_json](../modules/canonical_json.md)
- [controller](../modules/controller.md)
- [documentation_policy](../modules/documentation_policy.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [host_broker](../modules/host_broker.md)
- [protected_artifacts](../modules/protected_artifacts.md)
- [validation](../modules/validation.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as admit_calibration_run
    participant p1 as _open_store
    participant p2 as _load_run_locked
    participant p3 as _recheck_bound_controls
    participant p4 as _authority_freshness_failure
    participant p5 as _pre_admission_authority_freshness_failure
    participant p6 as _admit_local_oci
    participant p7 as _admit_external_broker
    participant p8 as _build_host_authorization
    participant p9 as _terminal_transition_locked
    participant p10 as _sha256_json
    participant p11 as _json_round_trip
    participant p12 as P0CalibrationTransitionError
    participant p13 as _has_indeterminate_admission_probe
    participant p14 as _validate_authority_grant
    participant p15 as _bounded_error
    participant p16 as _commit_transition
    participant p17 as _load_emergency_rejection
    participant p18 as _recover_pending_transaction
    participant p19 as OciRuntimeConfig.from_execution_manifest
    participant p20 as _block_ambiguous_recovery
    participant p21 as _persist_emergency_rejection
    participant p22 as create_oci_admission_probe_environment
    participant p23 as OciAdmissionProbeRequest.create
    participant p24 as _validate_host_authorization
    participant p25 as execute_oci_admission_probe
    participant p26 as _unknown_root_entries
    participant p27 as _load_control_workspace
    participant p28 as _validate_isolation_attestation
    participant p29 as isinstance (src/llm_wiki_cli/services….py:admit_calibration_run)
    participant p30 as store.lock
    p0->>p1: _open_store
    p0->>p2: _load_run_locked
    p0->>p3: _recheck_bound_controls
    p0->>p4: _authority_freshness_failure
    p0->>p5: _pre_admission_authority_freshness_failure
    p0->>p6: _admit_local_oci
    p0->>p7: _admit_external_broker
    p0->>p8: _build_host_authorization
    p0->>p9: _terminal_transition_locked
    p0->>p10: _sha256_json
    p0->>p11: _json_round_trip
    p0->>p12: P0CalibrationTransitionError
    p0->>p13: _has_indeterminate_admission_probe
    p0->>p14: _validate_authority_grant
    p0->>p15: _bounded_error
    p0->>p16: _commit_transition
    p2->>p17: _load_emergency_rejection
    p2->>p18: _recover_pending_transaction
    p6->>p19: OciRuntimeConfig.from_execution_manifest
    p2->>p20: _block_ambiguous_recovery
    p2->>p21: _persist_emergency_rejection
    p6->>p22: create_oci_admission_probe_environment
    p6->>p23: OciAdmissionProbeRequest.create
    p4->>p24: _validate_host_authorization
    p6->>p25: execute_oci_admission_probe
    p2->>p26: _unknown_root_entries
    p3->>p27: _load_control_workspace
    p4->>p28: _validate_isolation_attestation
    p0-->>p29: isinstance (src/llm_wiki_cli/services….py:admit_calibration_run)(authority_path, str)
    p0-->>p30: store.lock
```

> Call sequence diagram shows 30 of 1947 interactions; 1917 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 468 (467 omitted); unresolved 1 of 594 (593 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/calibration/controller.py:_open_store` | 2 | [src/llm_wiki_engine/protected_artifacts.py](../modules/protected_artifacts.md) | internal | 1 |
| `src/llm_wiki_cli/services/calibration/controller.py:_open_store` | 2 | [src/llm_wiki_cli/services/calibration/controller.py](../modules/controller.md) | internal | 1 |
| `src/llm_wiki_cli/services/calibration/controller.py:_open_store` | 2 | - | external | 1 |
| `src/llm_wiki_cli/services/calibration/controller.py:_load_run_locked` | 7 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/calibration/controller.py:_load_emergency_rejection` | 9 | - | unresolved | 7 |
| `src/llm_wiki_cli/services/calibration/controller.py:_load_emergency_rejection` | 9 | [src/llm_wiki_cli/services/calibration/controller.py](../modules/controller.md) | internal | 5 |
| `src/llm_wiki_cli/services/calibration/controller.py:_require_exact_fields` | 11 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 2 |
| `src/llm_wiki_engine/validation.py:require_exact_fields` | 12 | - | external | 9 |
> Omission summary shows 8 of 345 groups; 337 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 886; effect analysis evaluated: 552, partial: 19, unavailable: 315. Counts include steps omitted from the displayed trace.

Collector observations for 571 source steps with known totals: observed: 2752, emitted: 2665, omitted: 87. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `admit_calibration_run` | `available` | `partial` | `available` | `20` | `13` | `7` |
| `_open_store` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `ProtectedArtifactStore` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `P0CalibrationIntegrityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `str (src/llm_wiki_cli/services…controller.py:_open_store)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `store.lock` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_load_run_locked` | `available` | `evaluated` | `available` | `14` | `14` | `0` |
| `store.exists (src/llm_wiki_cli/services…oller.py:_load_run_locked)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_load_emergency_rejection` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `store.read_json (src/llm_wiki_cli/services…_load_emergency_rejection)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_require_exact_fields` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `require_exact_fields` | `available` | `partial` | `available` | `11` | `9` | `2` |

```mermaid
flowchart LR
    s1["1. admit_calibration_run"]
    s2["2. _open_store"]
    s3["3. ProtectedArtifactStore"]
    s4["4. P0CalibrationIntegrityError"]
    s5["5. str (src/llm_wiki_cli/services…controller.py:_open_store)"]
    s6["6. store.lock"]
    s7["7. _load_run_locked"]
    s8["8. store.exists (src/llm_wiki_cli/services…oller.py:_load_run_locked)"]
    s9["9. _load_emergency_rejection"]
    s10["10. store.read_json (src/llm_wiki_cli/services…_load_emergency_rejection)"]
    s11["11. _require_exact_fields"]
    s12["12. require_exact_fields"]
    s1 -->|"_open_store(root)"| s2
    s2 -->|"ProtectedArtifactStore(root)"| s3
    s2 -->|"P0CalibrationIntegrityError(str(...))"| s4
    s2 -. "str (src/llm_wiki_cli/services…controller.py:_open_store)(exc)" .-> s5
    s1 -. "store.lock(data not statically known)" .-> s6
    s1 -->|"_load_run_locked(store)"| s7
    s7 -. "store.exists (src/llm_wiki_cli/services…oller.py:_load_run_locked)('terminal-rejection.json')" .-> s8
    s7 -->|"_load_emergency_rejection(store)"| s9
    s9 -. "store.read_json (src/llm_wiki_cli/services…_load_emergency_rejection)('terminal-rejection.json')" .-> s10
    s9 -->|"_require_exact_fields(record, {...}, label='emergency rejection')"| s11
    s11 -->|"require_exact_fields(…)"| s12
    click s1 "../modules/controller.md"
    click s2 "../modules/controller.md"
    click s3 "../modules/protected_artifacts.md"
    click s4 "../modules/controller.md"
    click s7 "../modules/controller.md"
    click s9 "../modules/controller.md"
    click s11 "../modules/controller.md"
    click s12 "../modules/validation.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `admit_calibration_run` | `root: str \| Path`, `authority_grant: Mapping[str, Any]`, `broker_attestation: Mapping[str, Any] \| None` | `timezone`, `P0CalibrationError` | - | `_terminal_transition_locked(...)`, `_terminal_transition_locked(...)`, `run`, `_terminal_transition_locked(...)`, `_terminal_transition_locked(...)`, `_terminal_transition_locked(...)`, `_terminal_transition_locked(...)`, `_terminal_transition_locked(...)` |
| `_open_store` | `root: str \| Path` | `ProtectedArtifactError` | - | `ProtectedArtifactStore(...)` |
| `ProtectedArtifactStore` | `root: str \| Path`, `create: bool`, `max_root_bytes: int \| None` | - | `self._root`, `self._root_identity`, `self._max_root_bytes`, `self._thread_lock`, `self._lock_depth` | - |
| `P0CalibrationIntegrityError` | - | - | - | - |
| `str (src/llm_wiki_cli/services…controller.py:_open_store)` | - | - | - | - |
| `store.lock` | - | - | - | - |
| `_load_run_locked` | `store: ProtectedArtifactStore` | `P0CalibrationRecoveryError`, `P0CalibrationError`, `ProtectedArtifactError`, `ProtectedArtifactError`, `CALIBRATION_TERMINAL_STATES`, `P0CalibrationError`, `ProtectedArtifactError` | - | `_load_emergency_rejection(...)`, `_block_ambiguous_recovery(...)`, `_persist_emergency_rejection(...)`, `_terminal_transition_locked(...)`, `run`, `_persist_emergency_rejection(...)` |
| `store.exists (src/llm_wiki_cli/services…oller.py:_load_run_locked)` | - | - | - | - |
| `_load_emergency_rejection` | `store: ProtectedArtifactStore` | `P0_CALIBRATION_EMERGENCY_REJECTION_SCHEMA_VERSION`, `P0_CALIBRATION_DECISION_SCOPE` | - | `run` |
| `store.read_json (src/llm_wiki_cli/services…_load_emergency_rejection)` | - | - | - | - |
| `_require_exact_fields` | `payload: Mapping[str, Any]`, `fields: set[str]`, `label: str` | - | - | `require_shared_exact_fields(...)` |
| `require_exact_fields` | `value: object`, `allowed: Iterable[str]`, `required: Iterable[str]`, `mapping_error: _ValidationError`, `error_context: str`, `missing_error: _ErrorFactory`, `unknown_error: _ErrorFactory`, `invalid_error: Callable[[tuple[str, ...], tuple[str, ...]], Exception] \| None` | `Mapping` | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| admit_calibration_run | _open_store | 782 | `_open_store(root)` |
| _open_store | ProtectedArtifactStore | 5824 | `ProtectedArtifactStore(root)` |
| _open_store | P0CalibrationIntegrityError | 5826 | `P0CalibrationIntegrityError(str(...))` |
| _open_store | str (src/llm_wiki_cli/services…controller.py:_open_store) | 5826 | `str(exc)` |
| admit_calibration_run | store.lock | 783 | `store.lock(data not statically known)` |
| admit_calibration_run | _load_run_locked | 784 | `_load_run_locked(store)` |
| _load_run_locked | store.exists (src/llm_wiki_cli/services…oller.py:_load_run_locked) | 4771 | `store.exists('terminal-rejection.json')` |
| _load_run_locked | _load_emergency_rejection | 4772 | `_load_emergency_rejection(store)` |
| _load_emergency_rejection | store.read_json (src/llm_wiki_cli/services…_load_emergency_rejection) | 4931 | `store.read_json('terminal-rejection.json')` |
| _load_emergency_rejection | _require_exact_fields | 4932 | `_require_exact_fields(record, {...}, label='emergency rejection')` |
| _require_exact_fields | require_exact_fields | 6663 | `require_shared_exact_fields(payload, allowed=fields, required=fields, mapping_error=P0CalibrationSchemaError(...), missing_error=..., unknown_error=..., invalid_error=...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `admit_calibration_run` | `store.lock` | 783 |
| unresolved_call | `_load_run_locked` | `store.exists` | 4771 |
| unresolved_call | `_load_emergency_rejection` | `store.read_json` | 4931 |
| step_limit | `admit_calibration_run` | `first 12 steps` | 0 |
| truncated_flow | `admit_calibration_run` | `depth limit` | 0 |

## Behavior

This flow starts at `admit_calibration_run` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

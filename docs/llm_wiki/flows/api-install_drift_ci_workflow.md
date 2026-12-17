# install_drift_ci_workflow

**Entry point:** `install_drift_ci_workflow` (`api`)
**Source:** [ci_installer](../modules/ci_installer.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [ci_installer](../modules/ci_installer.md), [current_contracts](../modules/current_contracts.md), [filesystem_guard](../modules/filesystem_guard.md), and 14 more

**Complete modules touched:**

- [canonical_json](../modules/canonical_json.md)
- [ci_installer](../modules/ci_installer.md)
- [current_contracts](../modules/current_contracts.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [host](../modules/host.md)
- [io](../modules/io.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [maintenance_state](../modules/maintenance_state.md)
- [manifest_storage](../modules/manifest_storage.md)
- [path_policy](../modules/path_policy.md)
- [source_selection](../modules/source_selection.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)
- [wiki_lifecycle](../modules/wiki_lifecycle.md)
- [wiki_surface](../modules/wiki_surface.md)
- [wiki_write_basis](../modules/wiki_write_basis.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as install_drift_ci_workflow
    participant p1 as normalize_action_ref
    participant p2 as _portable_project_path
    participant p3 as _project_root
    participant p4 as _validate_managed_wiki_roots
    participant p5 as _install_workflow
    participant p6 as InstallCiError
    participant p7 as _with_ownership_checksum
    participant p8 as _without_github_expression
    participant p9 as _project_directory
    participant p10 as _validate_workflow_target
    participant p11 as _validated_project_path
    participant p12 as classify_wiki_lifecycle
    participant p13 as _validate_default_selection_contract
    participant p14 as is_unmodified_managed_workflow
    participant p15 as ensure_guarded_directory
    participant p16 as atomic_write_guarded_bytes
    participant p17 as require_repository_relative_path
    participant p18 as locate_exact_repository_path
    participant p19 as first_unsafe_path_component
    participant p20 as is_pristine_wiki_target
    participant p21 as SyncManifest.load
    participant p22 as resolve_source_selection
    participant p23 as guard_windows_directory_chain
    participant p24 as validate_persisted_source_selection_identity
    participant p25 as _atomic_write_guarded_bytes_windows
    participant p26 as _atomic_write_private_bytes_posix
    participant p27 as _locate_exact_path
    participant p28 as source_selection_identity_from_generation_inputs
    participant p29 as yaml.safe_dump
    participant p30 as path.lower().split
    p0->>p1: normalize_action_ref
    p0->>p2: _portable_project_path
    p0->>p3: _project_root
    p0->>p4: _validate_managed_wiki_roots
    p0->>p5: _install_workflow
    p0->>p6: InstallCiError
    p0->>p7: _with_ownership_checksum
    p2->>p8: _without_github_expression
    p4->>p9: _project_directory
    p5->>p10: _validate_workflow_target
    p2->>p11: _validated_project_path
    p4->>p12: classify_wiki_lifecycle
    p4->>p13: _validate_default_selection_contract
    p5->>p14: is_unmodified_managed_workflow
    p5->>p15: ensure_guarded_directory
    p5->>p16: atomic_write_guarded_bytes
    p11->>p17: require_repository_relative_path
    p9->>p18: locate_exact_repository_path
    p9->>p19: first_unsafe_path_component
    p12->>p20: is_pristine_wiki_target
    p13->>p21: SyncManifest.load
    p13->>p22: resolve_source_selection
    p15->>p23: guard_windows_directory_chain
    p13->>p24: validate_persisted_source_selection_identity
    p16->>p25: _atomic_write_guarded_bytes_windows
    p16->>p26: _atomic_write_private_bytes_posix
    p18->>p27: _locate_exact_path
    p24->>p28: source_selection_identity_from_generation_inputs
    p0-->>p29: yaml.safe_dump(path, default_style='"', width=...)
    p0-->>p30: path.lower().split('/')
```

> Call sequence diagram shows 30 of 1036 interactions; 1006 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 426 (425 omitted); unresolved 1 of 209 (208 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/ci_installer.py:normalize_action_ref` | 2 | - | external | 1 |
| `src/llm_wiki_cli/services/ci_installer.py:normalize_action_ref` | 2 | - | unresolved | 2 |
| `src/llm_wiki_cli/services/ci_installer.py:normalize_action_ref` | 2 | [src/llm_wiki_cli/services/ci_installer.py](../modules/ci_installer.md) | internal | 1 |
| `src/llm_wiki_cli/services/ci_installer.py:_without_github_expression` | 9 | [src/llm_wiki_cli/services/ci_installer.py](../modules/ci_installer.md) | internal | 1 |
| `src/llm_wiki_engine/validation.py:require_repository_relative_path` | 12 | - | external | 7 |
| `src/llm_wiki_engine/validation.py:require_repository_relative_path` | 12 | [src/llm_wiki_engine/validation.py](../modules/validation.md) | internal | 4 |
| `src/llm_wiki_engine/validation.py:_syntax_key` | 14 | - | external | 6 |
| `src/llm_wiki_engine/validation.py:_known_syntax` | 21 | - | unresolved | 2 |
> Omission summary shows 8 of 223 groups; 215 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 402; effect analysis evaluated: 205, partial: 18, unavailable: 179. Counts include steps omitted from the displayed trace.

Collector observations for 223 source steps with known totals: observed: 1340, emitted: 1282, omitted: 58. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `install_drift_ci_workflow` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `normalize_action_ref` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `isinstance (src/llm_wiki_cli/services…r.py:normalize_action_ref)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_ACTION_REF_RE.fullmatch` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `InstallCiError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `value.lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `InstallCiError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_portable_project_path` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_without_github_expression` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `InstallCiError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_validated_project_path` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `require_repository_relative_path` | `available` | `partial` | `available` | `14` | `10` | `4` |

```mermaid
flowchart LR
    s1["1. install_drift_ci_workflow"]
    s2["2. normalize_action_ref"]
    s3["3. isinstance (src/llm_wiki_cli/services…r.py:normalize_action_ref)"]
    s4["4. _ACTION_REF_RE.fullmatch"]
    s5["5. InstallCiError"]
    s6["6. value.lower"]
    s7["7. InstallCiError"]
    s8["8. _portable_project_path"]
    s9["9. _without_github_expression"]
    s10["10. InstallCiError"]
    s11["11. _validated_project_path"]
    s12["12. require_repository_relative_path"]
    s1 -->|"normalize_action_ref(action_ref)"| s2
    s2 -. "isinstance (src/llm_wiki_cli/services…r.py:normalize_action_ref)(value, str)" .-> s3
    s2 -. "_ACTION_REF_RE.fullmatch(value)" .-> s4
    s2 -->|"InstallCiError('--action-ref must be exactly 40 hexadecimal characters')"| s5
    s2 -. "value.lower(data not statically known)" .-> s6
    s1 -->|"InstallCiError(...)"| s7
    s1 -->|"_portable_project_path(src_dir, label='--src-dir', allow_root=True)"| s8
    s8 -->|"_without_github_expression(_validated_project_path(...), label=label)"| s9
    s9 -->|"InstallCiError(...)"| s10
    s8 -->|"_validated_project_path(value, label=label)"| s11
    s11 -->|"require_repository_relative_path(…)"| s12
    click s1 "../modules/ci_installer.md"
    click s2 "../modules/ci_installer.md"
    click s5 "../modules/ci_installer.md"
    click s7 "../modules/ci_installer.md"
    click s8 "../modules/ci_installer.md"
    click s9 "../modules/ci_installer.md"
    click s10 "../modules/ci_installer.md"
    click s11 "../modules/ci_installer.md"
    click s12 "../modules/validation.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `install_drift_ci_workflow` | `action_ref: str`, `src_dir: str`, `wiki_dir: str`, `dry_run: bool`, `project_root: str \| Path \| None` | `DRIFT_PROVIDER_REF`, `DRIFT_PROVIDER_REF`, `DEFAULT_LAYOUT`, `DRIFT_WORKFLOW_PATH`, `DRIFT_WORKFLOW_SCHEMA` | - | `_install_workflow(...)` |
| `normalize_action_ref` | `value: object` | - | - | `value.lower(...)` |
| `isinstance (src/llm_wiki_cli/services…r.py:normalize_action_ref)` | - | - | - | - |
| `_ACTION_REF_RE.fullmatch` | - | - | - | - |
| `InstallCiError` | - | - | - | - |
| `value.lower` | - | - | - | - |
| `InstallCiError` | - | - | - | - |
| `_portable_project_path` | `value: object`, `label: str`, `allow_root: bool` | - | - | `'.'`, `_without_github_expression(...)` |
| `_without_github_expression` | `path: str`, `label: str` | - | - | `path` |
| `InstallCiError` | - | - | - | - |
| `_validated_project_path` | `value: object`, `label: str` | - | - | `require_repository_relative_path(...)` |
| `require_repository_relative_path` | `value: object`, `text_error: Exception`, `posix_error: Exception`, `normalized_error: Exception`, `absolute_error: Exception \| None`, `separator_error: Exception \| None`, `control_error: Exception \| None`, `reject_delete_character: bool` | - | - | `cached`, `_remember_syntax(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| install_drift_ci_workflow | normalize_action_ref | 415 | `normalize_action_ref(action_ref)` |
| normalize_action_ref | isinstance (src/llm_wiki_cli/services…r.py:normalize_action_ref) | 129 | `isinstance(value, str)` |
| normalize_action_ref | _ACTION_REF_RE.fullmatch | 129 | `_ACTION_REF_RE.fullmatch(value)` |
| normalize_action_ref | InstallCiError | 130 | `InstallCiError('--action-ref must be exactly 40 hexadecimal characters')` |
| normalize_action_ref | value.lower | 131 | `value.lower(data not statically known)` |
| install_drift_ci_workflow | InstallCiError | 417 | `InstallCiError(...)` |
| install_drift_ci_workflow | _portable_project_path | 420 | `_portable_project_path(src_dir, label='--src-dir', allow_root=True)` |
| _portable_project_path | _without_github_expression | 166 | `_without_github_expression(_validated_project_path(...), label=label)` |
| _without_github_expression | InstallCiError | 159 | `InstallCiError(...)` |
| _portable_project_path | _validated_project_path | 167 | `_validated_project_path(value, label=label)` |
| _validated_project_path | require_repository_relative_path | 135 | `require_repository_relative_path(value, text_error=InstallCiError(...), posix_error=InstallCiError(...), normalized_error=InstallCiError(...), absolute_error=InstallCiError(...), separator_error=InstallCiError(...), control_error=InstallCiError(...), reject_delete_character=True, leading_backslash_is_absolute=True, portability_error=InstallCiError(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `normalize_action_ref` | `isinstance` | 129 |
| unresolved_call | `normalize_action_ref` | `_ACTION_REF_RE.fullmatch` | 129 |
| unresolved_call | `normalize_action_ref` | `value.lower` | 131 |
| step_limit | `install_drift_ci_workflow` | `first 12 steps` | 0 |
| truncated_flow | `install_drift_ci_workflow` | `depth limit` | 0 |

## Behavior

This flow starts at `install_drift_ci_workflow` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

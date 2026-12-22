# extract_source

**Entry point:** `extract_source` (`api`)
**Source:** [api](../modules/api.md)
**Modules touched:** [analysis_capture](../modules/analysis_capture.md), [api](../modules/api.md), [api_contracts](../modules/api_contracts.md), [common](../modules/common.md), and 39 more

**Complete modules touched:**

- [analysis_capture](../modules/analysis_capture.md)
- [api](../modules/api.md)
- [api_contracts](../modules/api_contracts.md)
- [common](../modules/common.md)
- [data_flow](../modules/data_flow.md)
- [dependency_versions](../modules/dependency_versions.md)
- [dockerfile_parser](../modules/dockerfile_parser.md)
- [domain_pack](../modules/domain_pack.md)
- [entrypoints](../modules/entrypoints.md)
- [extraction_jobs](../modules/extraction_jobs.md)
- [extraction_service](../modules/extraction_service.md)
- [extractor_helpers](../modules/extractor_helpers.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [gitignore](../modules/gitignore.md)
- [go_calls](../modules/go_calls.md)
- [helper_cache](../modules/helper_cache.md)
- [helper_runtime](../modules/helper_runtime.md)
- [host](../modules/host.md)
- [imports](../modules/imports.md)
- [inventory_cache](../modules/inventory_cache.md)
- [inventory_trust](../modules/inventory_trust.md)
- [io](../modules/io.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [packages](../modules/packages.md)
- [path_policy](../modules/path_policy.md)
- [paths](../modules/paths.md)
- [plugins](../modules/plugins.md)
- [progress](../modules/progress.md)
- [python_bindings](../modules/python_bindings.md)
- [python_calls](../modules/python_calls.md)
- [python_contracts](../modules/python_contracts.md)
- [python_implementation](../modules/python_implementation.md)
- [python_imports](../modules/python_imports.md)
- [python_observations](../modules/python_observations.md)
- [resource_diagnostics](../modules/resource_diagnostics.md)
- [services_dependencies](../modules/services_dependencies.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [validation](../modules/validation.md)
- [yaml_syntax](../modules/yaml_syntax.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as extract_source
    participant p1 as build_extract_payload
    participant p2 as _caused_by
    participant p3 as WorkspaceStateError
    participant p4 as _path_error_field
    participant p5 as InvalidRequestError
    participant p6 as validate_source_root
    participant p7 as validate_source_paths
    participant p8 as _source_snapshot_for_inventory_request
    participant p9 as _git_changed_files
    participant p10 as _build_extract_source_snapshot
    participant p11 as _partition_snapshot_git_changes
    participant p12 as analyze_dependencies
    participant p13 as build_api_contracts
    participant p14 as _data_flow_details_contract
    participant p15 as _extract_output_paths
    participant p16 as get_inventory_result
    participant p17 as get_docker_inventory
    participant p18 as unsupported_source_summary
    participant p19 as read_console_scripts
    participant p20 as detect_entry_points
    participant p21 as attach_routes_to_entry_points
    participant p22 as resolve_call_edges
    participant p23 as build_flow_context
    participant p24 as build_data_flow_context
    participant p25 as analyze_data_flow_detailed
    participant p26 as build_flow_detailed
    participant p27 as _summarize_inventory
    participant p28 as validate_path
    participant p29 as str (src/llm_wiki_cli/api.py:extract_source)
    participant p30 as package_filter.strip
    p0->>p1: build_extract_payload
    p0->>p2: _caused_by
    p0->>p3: WorkspaceStateError
    p0->>p4: _path_error_field
    p0->>p5: InvalidRequestError
    p1->>p6: validate_source_root
    p1->>p7: validate_source_paths
    p1->>p8: _source_snapshot_for_inventory_request
    p1->>p9: _git_changed_files
    p1->>p10: _build_extract_source_snapshot
    p1->>p11: _partition_snapshot_git_changes
    p1->>p12: analyze_dependencies
    p1->>p13: build_api_contracts
    p1->>p14: _data_flow_details_contract
    p1->>p15: _extract_output_paths
    p1->>p16: get_inventory_result
    p1->>p17: get_docker_inventory
    p1->>p18: unsupported_source_summary
    p1->>p19: read_console_scripts
    p1->>p20: detect_entry_points
    p1->>p21: attach_routes_to_entry_points
    p1->>p22: resolve_call_edges
    p1->>p23: build_flow_context
    p1->>p24: build_data_flow_context
    p1->>p25: analyze_data_flow_detailed
    p1->>p26: build_flow_detailed
    p1->>p27: _summarize_inventory
    p6->>p28: validate_path
    p0-->>p29: str (src/llm_wiki_cli/api.py:extract_source)(exc)
    p1-->>p30: package_filter.strip
```

> Call sequence diagram shows 30 of 3431 interactions; 3401 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1129 (1128 omitted); unresolved 1 of 1416 (1415 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/path_policy.py:validate_path` | 4 | [src/llm_wiki_engine/path_policy.py](../modules/path_policy.md) | internal | 2 |
| `src/llm_wiki_engine/path_policy.py:validate_path` | 4 | - | unresolved | 5 |
| `src/llm_wiki_engine/path_policy.py:validate_path` | 4 | [src/llm_wiki_engine/host.py](../modules/host.md) | internal | 2 |
| `src/llm_wiki_engine/host.py:current_host` | 8 | - | unresolved | 1 |
| `src/llm_wiki_engine/path_policy.py:validate_source_root` | 3 | - | unresolved | 6 |
| `src/llm_wiki_engine/path_policy.py:validate_source_root` | 3 | - | external | 10 |
| `src/llm_wiki_engine/path_policy.py:validate_source_root` | 3 | [src/llm_wiki_engine/host.py](../modules/host.md) | internal | 1 |
| `src/llm_wiki_engine/path_policy.py:validate_source_root` | 3 | [src/llm_wiki_engine/path_policy.py](../modules/path_policy.md) | internal | 6 |
> Omission summary shows 8 of 783 groups; 775 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 887; effect analysis evaluated: 725, partial: 42, unavailable: 120. Counts include steps omitted from the displayed trace.

Collector observations for 767 source steps with known totals: observed: 4627, emitted: 4492, omitted: 135. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `extract_source` | `available` | `partial` | `available` | `14` | `12` | `2` |
| `build_extract_payload` | `available` | `partial` | `available` | `35` | `21` | `14` |
| `validate_source_root` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `validate_path` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `PathValidationError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `(…).resolve (src/llm_wiki_engine/path_policy.py:validate_path)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `current_host` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_ACTIVE.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `current_host().cwd().resolve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `current_host` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. extract_source"]
    s2["2. build_extract_payload"]
    s3["3. validate_source_root"]
    s4["4. validate_path"]
    s5["5. PathValidationError"]
    s6["6. (…).resolve (src/llm_wiki_engine/path_policy.py:validate_path)"]
    s7["7. current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)"]
    s8["8. current_host"]
    s9["9. _ACTIVE.get"]
    s10["10. current_host().cwd().resolve"]
    s11["11. current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)"]
    s12["12. current_host"]
    s1 -->|"build_extract_payload(…)"| s2
    s2 -->|"validate_source_root(src_dir, '--src-dir', allow_external=allow_external_src)"| s3
    s3 -->|"validate_path(path, label)"| s4
    s4 -->|"PathValidationError(...)"| s5
    s4 -. "(…).resolve (src/llm_wiki_engine/path_policy.py:validate_path)(data not statically known)" .-> s6
    s4 -. "current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)(data not statically known)" .-> s7
    s4 -->|"current_host(data not statically known)"| s8
    s8 -. "_ACTIVE.get(data not statically known)" .-> s9
    s4 -. "current_host().cwd().resolve(data not statically known)" .-> s10
    s4 -. "current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)(data not statically known)" .-> s11
    s4 -->|"current_host(data not statically known)"| s12
    click s1 "../modules/api.md"
    click s2 "../modules/extraction_service.md"
    click s3 "../modules/path_policy.md"
    click s4 "../modules/path_policy.md"
    click s5 "../modules/path_policy.md"
    click s8 "../modules/host.md"
    click s12 "../modules/host.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `extract_source` | `src_dir: str`, `changed: bool`, `summary: bool`, `deep: bool`, `paths: list[str] \| None`, `package: str \| None`, `include_empty: bool`, `allow_external_src: bool` | `PathValidationError`, `extract_cmd`, `ExtractSourceResult` | - | `cast(...)` |
| `build_extract_payload` | `src_dir: str`, `changed: bool`, `summary: bool`, `deep: bool`, `paths: list[str] \| None`, `package_filter: str \| None`, `include_empty: bool`, `helper_cache_dir: str \| None` | `EXTRACT_SCHEMA_VERSION`, `DEFAULT_FLOW_DEPTH`, `EXTRACT_SCHEMA_VERSION` | `empty_output[...]`, `empty_output[...]`, `empty_output[...]`, `empty_output[...]`, `output[...]`, `output[...]`, `output[...]`, `output[...]` | `ExtractPayloadResult(...)`, `ExtractPayloadResult(...)` |
| `validate_source_root` | `path: str`, `label: str`, `allow_external: bool` | `sys`, `os`, `WindowsSecurityGuardError`, `sys` | - | `validate_path(...)`, `resolved` |
| `validate_path` | `path: str`, `label: str` | - | - | `resolved` |
| `PathValidationError` | - | - | - | - |
| `(…).resolve (src/llm_wiki_engine/path_policy.py:validate_path)` | - | - | - | - |
| `current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)` | - | - | - | - |
| `current_host` | - | `_DEFAULT` | - | `...` |
| `_ACTIVE.get` | - | - | - | - |
| `current_host().cwd().resolve` | - | - | - | - |
| `current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path)` | - | - | - | - |
| `current_host` | - | `_DEFAULT` | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| extract_source | build_extract_payload | 1422 | `extract_cmd.build_extract_payload(src_dir, changed=changed, summary=summary, deep=deep, paths=paths, package_filter=package, include_empty=include_empty, allow_external_src=allow_external_src, read_only=read_only, source_selection=source_selection)` |
| build_extract_payload | validate_source_root | 2473 | `validate_source_root(src_dir, '--src-dir', allow_external=allow_external_src)` |
| validate_source_root | validate_path | 127 | `validate_path(path, label)` |
| validate_path | PathValidationError | 102 | `PathValidationError(...)` |
| validate_path | (…).resolve (src/llm_wiki_engine/path_policy.py:validate_path) | 103 | `(current_host().cwd() / path).resolve(data not statically known)` |
| validate_path | current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path) | 103 | `current_host().cwd(data not statically known)` |
| validate_path | current_host | 103 | `current_host(data not statically known)` |
| current_host | _ACTIVE.get | 167 | `_ACTIVE.get(data not statically known)` |
| validate_path | current_host().cwd().resolve | 104 | `current_host().cwd().resolve(data not statically known)` |
| validate_path | current_host().cwd (src/llm_wiki_engine/path_policy.py:validate_path) | 104 | `current_host().cwd(data not statically known)` |
| validate_path | current_host | 104 | `current_host(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `validate_path` | `(current_host().cwd() / path).resolve` | 103 |
| unresolved_call | `validate_path` | `current_host().cwd` | 103 |
| unresolved_call | `current_host` | `_ACTIVE.get` | 167 |
| unresolved_call | `validate_path` | `current_host().cwd().resolve` | 104 |
| unresolved_call | `validate_path` | `current_host().cwd` | 104 |
| step_limit | `extract_source` | `first 12 steps` | 0 |
| truncated_flow | `extract_source` | `depth limit` | 0 |

## Behavior

Returns the stable extraction payload directly instead of printing it. The API
supports changed, summary, deep, path, package, and source-selection controls
and defaults to a read-only source boundary. It maps invalid options, path
policy failures, and extractor/workspace failures to distinct public API error
types so callers need not parse command output.

Python import observations include class and method scopes without duplicating declaration metadata. Consumers can distinguish dependency imports from captured module bindings; raw extraction still performs no owning evidence repair.

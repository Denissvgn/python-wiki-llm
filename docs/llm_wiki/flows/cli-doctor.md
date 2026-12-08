# doctor

**Entry point:** `run` (`cli`)
**Source:** [doctor_cmd](../modules/doctor_cmd.md)
**Modules touched:** [analysis_capture](../modules/analysis_capture.md), [analysis_targets](../modules/analysis_targets.md), [api](../modules/api.md), [canonical_json](../modules/canonical_json.md), and 75 more

**Complete modules touched:**

- [analysis_capture](../modules/analysis_capture.md)
- [analysis_targets](../modules/analysis_targets.md)
- [api](../modules/api.md)
- [canonical_json](../modules/canonical_json.md)
- [capability_diagnostics](../modules/capability_diagnostics.md)
- [common](../modules/common.md)
- [data_flow](../modules/data_flow.md)
- [doctor_cmd](../modules/doctor_cmd.md)
- [doctor_service](../modules/doctor_service.md)
- [domain_pack](../modules/domain_pack.md)
- [entrypoints](../modules/entrypoints.md)
- [extraction_jobs](../modules/extraction_jobs.md)
- [extraction_service](../modules/extraction_service.md)
- [extractor_helpers](../modules/extractor_helpers.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [flow_followup](../modules/flow_followup.md)
- [gitignore](../modules/gitignore.md)
- [health_contract](../modules/health_contract.md)
- [health_details](../modules/health_details.md)
- [health_policy](../modules/health_policy.md)
- [health_summary](../modules/health_summary.md)
- [helper_cache](../modules/helper_cache.md)
- [helper_runtime](../modules/helper_runtime.md)
- [historical_retirement](../modules/historical_retirement.md)
- [host](../modules/host.md)
- [immutable](../modules/immutable.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [integrations](../modules/integrations.md)
- [inventory_cache](../modules/inventory_cache.md)
- [io](../modules/io.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_cmd](../modules/knowledge_cmd.md)
- [knowledge_consumption](../modules/knowledge_consumption.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_freshness](../modules/knowledge_freshness.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_graph](../modules/knowledge_graph.md)
- [knowledge_kinds](../modules/knowledge_kinds.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_model](../modules/knowledge_model.md)
- [knowledge_observability](../modules/knowledge_observability.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_packs](../modules/knowledge_packs.md)
- [knowledge_reuse_format](../modules/knowledge_reuse_format.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_diagnostics](../modules/knowledge_storage_diagnostics.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [knowledge_validators](../modules/knowledge_validators.md)
- [knowledge_verification](../modules/knowledge_verification.md)
- [lint_service](../modules/lint_service.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_state](../modules/maintenance_state.md)
- [manifest_storage](../modules/manifest_storage.md)
- [markdown_sections](../modules/markdown_sections.md)
- [module_coverage](../modules/module_coverage.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [path_policy](../modules/path_policy.md)
- [paths](../modules/paths.md)
- [plugins](../modules/plugins.md)
- [progress](../modules/progress.md)
- [runtime_output](../modules/runtime_output.md)
- [section_ownership](../modules/section_ownership.md)
- [services_dependencies](../modules/services_dependencies.md)
- [source_retirement](../modules/source_retirement.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [sync_analysis](../modules/sync_analysis.md)
- [sync_manifest](../modules/sync_manifest.md)
- [team](../modules/team.md)
- [typescript_helper_identity](../modules/typescript_helper_identity.md)
- [validation](../modules/validation.md)
- [wiki_git_delivery](../modules/wiki_git_delivery.md)
- [wiki_lifecycle](../modules/wiki_lifecycle.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_surface](../modules/wiki_surface.md)
- [yaml_formats](../modules/yaml_formats.md)
- [yaml_syntax](../modules/yaml_syntax.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as run
    participant p1 as _report_storage
    participant p2 as validate_path
    participant p3 as inspect_targets
    participant p4 as load_targets
    participant p5 as get_analysis_input_status
    participant p6 as build_capability_doctor
    participant p7 as extraction_job_request_from_args
    participant p8 as render_capability_doctor
    participant p9 as render_doctor_text
    participant p10 as _render_analysis_input_text
    participant p11 as build_doctor_report
    participant p12 as storage_report
    participant p13 as analysis_input_status
    participant p14 as build_capability_diagnostics
    participant p15 as extraction_job_request_for
    participant p16 as _wiki_root
    participant p17 as StorageReadSession.read
    participant p18 as parse_knowledge_index
    participant p19 as SyncManifest.load
    participant p20 as render_capability_doctor.<locals>.command
    participant p21 as _render_doctor_payload
    participant p22 as compare_targets
    participant p23 as _require_relative_name
    participant p24 as _record
    participant p25 as validate_source_root
    participant p26 as _string
    participant p27 as build_source_snapshot
    participant p28 as _absolute_path
    participant p29 as getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)
    participant p30 as report.to_payload (src/llm_wiki_cli/commands/doctor_cmd.py:run)
    p0->>p1: _report_storage
    p0->>p2: validate_path
    p0->>p3: inspect_targets
    p0->>p4: load_targets
    p0->>p5: get_analysis_input_status
    p0->>p6: build_capability_doctor
    p0->>p7: extraction_job_request_from_args
    p0->>p8: render_capability_doctor
    p0->>p9: render_doctor_text
    p0->>p10: _render_analysis_input_text
    p0->>p11: build_doctor_report
    p1->>p12: storage_report
    p5->>p13: analysis_input_status
    p6->>p14: build_capability_diagnostics
    p7->>p15: extraction_job_request_for
    p1->>p16: _wiki_root
    p3->>p17: StorageReadSession.read
    p3->>p18: parse_knowledge_index
    p3->>p19: SyncManifest.load
    p8->>p20: render_capability_doctor.<locals>.command
    p8->>p21: _render_doctor_payload
    p3->>p22: compare_targets
    p17->>p23: _require_relative_name
    p18->>p24: _record
    p14->>p25: validate_source_root
    p18->>p26: _string
    p14->>p27: build_source_snapshot
    p12->>p28: _absolute_path
    p0-->>p29: getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)(args, 'report_schema', 'auto')
    p0-->>p30: report.to_payload (src/llm_wiki_cli/commands/doctor_cmd.py:run)(report_schema=report_schema)
```

> Call sequence diagram shows 30 of 2993 interactions; 2963 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 879 (878 omitted); unresolved 1 of 811 (810 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/commands/doctor_cmd.py:run` | 1 | - | external | 41 |
| `src/llm_wiki_engine/knowledge_storage_diagnostics.py:storage_report` | 5 | - | external | 4 |
| `src/llm_wiki_engine/knowledge_storage_diagnostics.py:storage_report` | 5 | [src/llm_wiki_engine/knowledge_storage.py](../modules/knowledge_storage.md) | internal | 1 |
| `src/llm_wiki_engine/knowledge_storage_io.py:_absolute_path` | 9 | - | external | 4 |
| `src/llm_wiki_engine/knowledge_storage_io.py:_absolute_path` | 9 | [src/llm_wiki_engine/io.py](../modules/io.md) | internal | 1 |
| `src/llm_wiki_engine/io.py:first_unsafe_path_component` | 12 | - | external | 19 |
| `src/llm_wiki_engine/io.py:first_unsafe_path_component` | 12 | - | unresolved | 6 |
| `src/llm_wiki_engine/io.py:first_unsafe_path_component` | 12 | [src/llm_wiki_engine/host.py](../modules/host.md) | internal | 1 |
> Omission summary shows 8 of 751 groups; 743 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1304; effect analysis evaluated: 926, partial: 45, unavailable: 333. Counts include steps omitted from the displayed trace.

Collector observations for 971 source steps with known totals: observed: 5588, emitted: 5216, omitted: 372. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `run` | `available` | `partial` | `available` | `15` | `14` | `1` |
| `getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_report_storage` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `storage_report` | `available` | `evaluated` | `available` | `14` | `14` | `0` |
| `type (src/llm_wiki_engine/knowl…nostics.py:storage_report)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `type (src/llm_wiki_engine/knowl…nostics.py:storage_report)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `KnowledgeStorageError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_absolute_path` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `first_unsafe_path_component` | `available` | `evaluated` | `available` | `14` | `14` | `0` |

```mermaid
flowchart LR
    s1["1. run"]
    s2["2. getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)"]
    s3["3. getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)"]
    s4["4. _report_storage"]
    s5["5. storage_report"]
    s6["6. type (src/llm_wiki_engine/knowl…nostics.py:storage_report)"]
    s7["7. type (src/llm_wiki_engine/knowl…nostics.py:storage_report)"]
    s8["8. KnowledgeStorageError"]
    s9["9. _absolute_path"]
    s10["10. Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)"]
    s11["11. os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)"]
    s12["12. first_unsafe_path_component"]
    s1 -. "getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)(args, 'report_schema', 'auto')" .-> s2
    s1 -. "getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)(args, 'storage', False)" .-> s3
    s1 -->|"_report_storage(args)"| s4
    s4 -->|"storage_report(_wiki_root(...), full=True)"| s5
    s5 -. "type (src/llm_wiki_engine/knowl…nostics.py:storage_report)(full)" .-> s6
    s5 -. "type (src/llm_wiki_engine/knowl…nostics.py:storage_report)(require_referenced)" .-> s7
    s5 -->|"KnowledgeStorageError('request', 'use a boolean full flag and both explicit Git range endpoints')"| s8
    s5 -->|"_absolute_path(Path(...))"| s9
    s9 -. "Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)(os.path.abspath(...))" .-> s10
    s9 -. "os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)(path)" .-> s11
    s9 -->|"first_unsafe_path_component(path)"| s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    b3["output print"]
    s1 -. "output print" .-> b3
    b4["output print"]
    s1 -. "output print" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    b7["output print"]
    s1 -. "output print" .-> b7
    click s1 "../modules/doctor_cmd.md"
    click s4 "../modules/doctor_cmd.md"
    click s5 "../modules/knowledge_storage_diagnostics.md"
    click s8 "../modules/knowledge_storage.md"
    click s9 "../modules/knowledge_storage_io.md"
    click s12 "../modules/io.md"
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
| `run` | `args` | `DEFAULT_WIKI_DIR` | - | `none`, `none`, `none`, `none` |
| `getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)` | - | - | - | - |
| `getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run)` | - | - | - | - |
| `_report_storage` | `args` | `os` | - | - |
| `storage_report` | `wiki_dir: str \| Path`, `full: bool`, `git_base: str \| None`, `git_head: str \| None`, `require_referenced: bool` | `MAX_EXPANDED_BYTES`, `KnowledgeStorageError` | `report[...]`, `report[...]`, `report[...]`, `report[...]` | `_referenced_storage_report(...)`, `_storage_report(...)`, `report` |
| `type (src/llm_wiki_engine/knowl…nostics.py:storage_report)` | - | - | - | - |
| `type (src/llm_wiki_engine/knowl…nostics.py:storage_report)` | - | - | - | - |
| `KnowledgeStorageError` | - | - | - | - |
| `_absolute_path` | `path: Path` | - | - | `path` |
| `Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | - | - | - | - |
| `os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | - | - | - | - |
| `first_unsafe_path_component` | `path: str \| Path`, `trusted_symlink_uids: Set[int] \| None`, `trusted_symlink_owner: Callable[[Path], bool] \| None` | `stat`, `os` | - | `lexical`, `None`, `current`, `current`, `current`, `current`, `current`, `None` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| run | getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run) | 65 | `getattr(args, 'report_schema', 'auto')` |
| run | getattr (src/llm_wiki_cli/commands/doctor_cmd.py:run) | 66 | `getattr(args, 'storage', False)` |
| run | _report_storage | 67 | `_report_storage(args)` |
| _report_storage | storage_report | 40 | `storage_report(_wiki_root(...), full=True)` |
| storage_report | type (src/llm_wiki_engine/knowl…nostics.py:storage_report) | 159 | `type(full)` |
| storage_report | type (src/llm_wiki_engine/knowl…nostics.py:storage_report) | 160 | `type(require_referenced)` |
| storage_report | KnowledgeStorageError | 163 | `KnowledgeStorageError('request', 'use a boolean full flag and both explicit Git range endpoints')` |
| storage_report | _absolute_path | 166 | `_absolute_path(Path(...))` |
| _absolute_path | Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path) | 49 | `Path(os.path.abspath(...))` |
| _absolute_path | os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path) | 49 | `os.path.abspath(path)` |
| _absolute_path | first_unsafe_path_component | 50 | `first_unsafe_path_component(path)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `run` | 84 |
| output | `print` | `run` | 86 |
| output | `print` | `run` | 88 |
| output | `print` | `run` | 94 |
| output | `print` | `run` | 95 |
| output | `print` | `run` | 107 |
| output | `print` | `run` | 138 |
| output | `print` | `run` | 161 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `run` | `getattr` | 65 |
| external_call | `run` | `getattr` | 66 |
| external_call | `storage_report` | `type` | 159 |
| external_call | `storage_report` | `type` | 160 |
| external_call | `_absolute_path` | `os.path.abspath` | 49 |
| step_limit | `run` | `first 12 steps` | 0 |
| truncated_flow | `run` | `depth limit` | 0 |

## Behavior

This flow starts at `run` and is classified as `cli`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

With `--target-runtime`, the command validates the local declaration/wiki paths and reads the target file and committed metadata. It reports matching declared provenance, registered portability, capture-required mismatches or unknown prerequisites without source inventory, extraction, helper setup or target execution. Aggregate qualification includes omitted rows. Exit 0 only establishes declared prerequisite alignment; exit 2 retains unresolved/capture requirements. Strict health and explicit comparison-policy requests must run separately. The diagnostic cannot replace fresh target-native proof or authorize a writer.

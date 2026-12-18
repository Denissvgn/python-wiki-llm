# export_context_metadata

**Entry point:** `export_context_metadata` (`api`)
**Source:** [api](../modules/api.md)
**Modules touched:** [analysis_compatibility](../modules/analysis_compatibility.md), [api](../modules/api.md), [bootstrap_runtime](../modules/bootstrap_runtime.md), [canonical_json](../modules/canonical_json.md), and 57 more

**Complete modules touched:**

- [analysis_compatibility](../modules/analysis_compatibility.md)
- [api](../modules/api.md)
- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [common](../modules/common.md)
- [context_budget](../modules/context_budget.md)
- [context_budget_format](../modules/context_budget_format.md)
- [context_metadata_export](../modules/context_metadata_export.md)
- [context_packet](../modules/context_packet.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [context_service](../modules/context_service.md)
- [data_flow](../modules/data_flow.md)
- [dependency_versions](../modules/dependency_versions.md)
- [domain_pack](../modules/domain_pack.md)
- [entrypoints](../modules/entrypoints.md)
- [extraction_service](../modules/extraction_service.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [gitignore](../modules/gitignore.md)
- [helper_runtime](../modules/helper_runtime.md)
- [host](../modules/host.md)
- [imports](../modules/imports.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [integrations](../modules/integrations.md)
- [io](../modules/io.md)
- [knowledge_consumption](../modules/knowledge_consumption.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_freshness](../modules/knowledge_freshness.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_observability](../modules/knowledge_observability.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_verification](../modules/knowledge_verification.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_state](../modules/maintenance_state.md)
- [maintenance_status](../modules/maintenance_status.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [path_policy](../modules/path_policy.md)
- [plugins](../modules/plugins.md)
- [publication_snapshot](../modules/publication_snapshot.md)
- [python_bindings](../modules/python_bindings.md)
- [python_calls](../modules/python_calls.md)
- [python_implementation](../modules/python_implementation.md)
- [python_imports](../modules/python_imports.md)
- [query_request_format](../modules/query_request_format.md)
- [services_dependencies](../modules/services_dependencies.md)
- [source_metadata](../modules/source_metadata.md)
- [source_retirement](../modules/source_retirement.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)
- [wiki_media](../modules/wiki_media.md)
- [wiki_surface](../modules/wiki_surface.md)
- [wiki_surface_index](../modules/wiki_surface_index.md)
- [yaml_formats](../modules/yaml_formats.md)
- [yaml_syntax](../modules/yaml_syntax.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as export_context_metadata (src/llm_wiki_cli/api.py)
    participant p1 as export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py)
    participant p2 as ArtifactIntegrityError
    participant p3 as WorkspaceStateError
    participant p4 as _read_envelope
    participant p5 as helper_operation
    participant p6 as capture_budget_read
    participant p7 as compact_packet_basis
    participant p8 as recover_source_metadata
    participant p9 as captured_source_priorities
    participant p10 as assert_bootstrap_output_excluded
    participant p11 as assert_budget_read_unchanged
    participant p12 as atomic_write_private_bytes
    participant p13 as uses_builtin_context_source
    participant p14 as _packet_basis
    participant p15 as _classified_sources
    participant p16 as budget_request_identity
    participant p17 as capture_context_read
    participant p18 as changes_digest
    participant p19 as _assert_selection_unchanged
    participant p20 as select_changes
    participant p21 as _digest
    participant p22 as _atomic_write_private_bytes_windows
    participant p23 as affected_page_map
    participant p24 as validate_source_metadata
    participant p25 as _atomic_write_private_bytes_posix
    participant p26 as compact_bytes
    participant p27 as compact_line_bytes
    participant p28 as _output_payload_path
    participant p29 as str (src/llm_wiki_cli/api.py:export_context_metadata)
    participant p30 as Path(…).expanduser (src/llm_wiki_cli/services…y:export_context_metadata)
    p0->>p1: export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py)
    p0->>p2: ArtifactIntegrityError
    p0->>p3: WorkspaceStateError
    p1->>p4: _read_envelope
    p1->>p5: helper_operation
    p1->>p6: capture_budget_read
    p1->>p7: compact_packet_basis
    p1->>p8: recover_source_metadata
    p1->>p9: captured_source_priorities
    p1->>p10: assert_bootstrap_output_excluded
    p1->>p11: assert_budget_read_unchanged
    p1->>p12: atomic_write_private_bytes
    p6->>p13: uses_builtin_context_source
    p7->>p14: _packet_basis
    p9->>p15: _classified_sources
    p7->>p16: budget_request_identity
    p6->>p17: capture_context_read
    p7->>p18: changes_digest
    p11->>p19: _assert_selection_unchanged
    p6->>p20: select_changes
    p8->>p21: _digest
    p12->>p22: _atomic_write_private_bytes_windows
    p6->>p23: affected_page_map
    p8->>p24: validate_source_metadata
    p12->>p25: _atomic_write_private_bytes_posix
    p6->>p26: compact_bytes
    p4->>p27: compact_line_bytes
    p10->>p28: _output_payload_path
    p0-->>p29: str (src/llm_wiki_cli/api.py:export_context_metadata)(exc)
    p1-->>p30: Path(…).expanduser (src/llm_wiki_cli/services…y:export_context_metadata)
```

> Call sequence diagram shows 30 of 2303 interactions; 2273 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 842 (841 omitted); unresolved 1 of 592 (591 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/context_metadata_export.py:_read_envelope` | 3 | - | external | 9 |
| `src/llm_wiki_cli/services/context_metadata_export.py:_read_envelope` | 3 | - | unresolved | 5 |
| `src/llm_wiki_cli/services/context_metadata_export.py:_read_envelope` | 3 | [src/llm_wiki_engine/context_budget_format.py](../modules/context_budget_format.md) | internal | 6 |
| `src/llm_wiki_engine/canonical_json.py:compact_line_bytes` | 17 | - | unresolved | 1 |
| `src/llm_wiki_engine/canonical_json.py:compact_line_bytes` | 17 | [src/llm_wiki_engine/canonical_json.py](../modules/canonical_json.md) | internal | 1 |
| `src/llm_wiki_engine/canonical_json.py:compact_text` | 19 | - | external | 1 |
| `src/llm_wiki_engine/context_budget_format.py:validate_budgeted_context_response` | 27 | [src/llm_wiki_engine/context_budget_format.py](../modules/context_budget_format.md) | internal | 2 |
| `src/llm_wiki_engine/context_budget_format.py:_validate` | 28 | [src/llm_wiki_engine/context_budget_format.py](../modules/context_budget_format.md) | internal | 6 |
> Omission summary shows 8 of 604 groups; 596 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 870; effect analysis evaluated: 599, partial: 42, unavailable: 229. Counts include steps omitted from the displayed trace.

Collector observations for 641 source steps with known totals: observed: 3806, emitted: 3590, omitted: 216. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `export_context_metadata (src/llm_wiki_cli/api.py)` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py)` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `_read_envelope` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.fdopen (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.open (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `stat.S_ISREG (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.fstat (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `stream.fileno (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `BudgetedContextResponseError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `stream.read (src/llm_wiki_cli/services…_export.py:_read_envelope)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. export_context_metadata (src/llm_wiki_cli/api.py)"]
    s2["2. export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py)"]
    s3["3. _read_envelope"]
    s4["4. getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s5["5. getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s6["6. os.fdopen (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s7["7. os.open (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s8["8. stat.S_ISREG (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s9["9. os.fstat (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s10["10. stream.fileno (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s11["11. BudgetedContextResponseError"]
    s12["12. stream.read (src/llm_wiki_cli/services…_export.py:_read_envelope)"]
    s1 -->|"export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py)(…)"| s2
    s2 -->|"_read_envelope(...)"| s3
    s3 -. "getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)(os, 'O_NONBLOCK', 0)" .-> s4
    s3 -. "getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)(os, 'O_BINARY', 0)" .-> s5
    s3 -. "os.fdopen (src/llm_wiki_cli/services…_export.py:_read_envelope)(os.open(...), 'rb')" .-> s6
    s3 -. "os.open (src/llm_wiki_cli/services…_export.py:_read_envelope)(path, flags)" .-> s7
    s3 -. "stat.S_ISREG (src/llm_wiki_cli/services…_export.py:_read_envelope)(...)" .-> s8
    s3 -. "os.fstat (src/llm_wiki_cli/services…_export.py:_read_envelope)(stream.fileno(...))" .-> s9
    s3 -. "stream.fileno (src/llm_wiki_cli/services…_export.py:_read_envelope)(data not statically known)" .-> s10
    s3 -->|"BudgetedContextResponseError('input must be a regular file')"| s11
    s3 -. "stream.read (src/llm_wiki_cli/services…_export.py:_read_envelope)(...)" .-> s12
    click s1 "../modules/api.md"
    click s2 "../modules/context_metadata_export.md"
    click s3 "../modules/context_metadata_export.md"
    click s11 "../modules/context_budget_format.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `export_context_metadata (src/llm_wiki_cli/api.py)` | `input_path: str \| Path`, `output_path: str \| Path`, `src_dir: str`, `wiki_dir: str`, `allow_external_src: bool`, `source_selection: str \| Path \| None`, `comparison_policy: str \| None` | - | - | `export(...)` |
| `export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py)` | `input_path: str \| Path`, `output_path: str \| Path`, `src_dir: str`, `wiki_dir: str`, `allow_external_src: bool`, `source_selection: str \| Path \| None` | `SOURCE_SELECTION_PATH`, `SOURCE_SELECTION_PATH`, `ContextMetadataDetails` | - | `cast(...)` |
| `_read_envelope` | `path: Path` | `os`, `MAX_METADATA_ENVELOPE_BYTES`, `MAX_METADATA_ENVELOPE_BYTES`, `CONTEXT_COMPACT_PROTOCOL_VERSION` | - | `envelope` |
| `getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |
| `getattr (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |
| `os.fdopen (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |
| `os.open (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |
| `stat.S_ISREG (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |
| `os.fstat (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |
| `stream.fileno (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |
| `BudgetedContextResponseError` | - | - | - | - |
| `stream.read (src/llm_wiki_cli/services…_export.py:_read_envelope)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| export_context_metadata (src/llm_wiki_cli/api.py) | export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py) | 1678 | `export(input_path, output_path, src_dir=src_dir, wiki_dir=wiki_dir, allow_external_src=allow_external_src, source_selection=source_selection)` |
| export_context_metadata (src/llm_wiki_cli/services…ontext_metadata_export.py) | _read_envelope | 92 | `_read_envelope(...)` |
| _read_envelope | getattr (src/llm_wiki_cli/services…_export.py:_read_envelope) | 43 | `getattr(os, 'O_NONBLOCK', 0)` |
| _read_envelope | getattr (src/llm_wiki_cli/services…_export.py:_read_envelope) | 43 | `getattr(os, 'O_BINARY', 0)` |
| _read_envelope | os.fdopen (src/llm_wiki_cli/services…_export.py:_read_envelope) | 44 | `os.fdopen(os.open(...), 'rb')` |
| _read_envelope | os.open (src/llm_wiki_cli/services…_export.py:_read_envelope) | 44 | `os.open(path, flags)` |
| _read_envelope | stat.S_ISREG (src/llm_wiki_cli/services…_export.py:_read_envelope) | 45 | `stat.S_ISREG(...)` |
| _read_envelope | os.fstat (src/llm_wiki_cli/services…_export.py:_read_envelope) | 45 | `os.fstat(stream.fileno(...))` |
| _read_envelope | stream.fileno (src/llm_wiki_cli/services…_export.py:_read_envelope) | 45 | `stream.fileno(data not statically known)` |
| _read_envelope | BudgetedContextResponseError | 46 | `BudgetedContextResponseError('input must be a regular file')` |
| _read_envelope | stream.read (src/llm_wiki_cli/services…_export.py:_read_envelope) | 47 | `stream.read(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_read_envelope` | `getattr` | 43 |
| external_call | `_read_envelope` | `os.fdopen` | 44 |
| external_call | `_read_envelope` | `os.open` | 44 |
| external_call | `_read_envelope` | `stat.S_ISREG` | 45 |
| external_call | `_read_envelope` | `os.fstat` | 45 |
| unresolved_call | `_read_envelope` | `stream.fileno` | 45 |
| unresolved_call | `_read_envelope` | `stream.read` | 47 |
| step_limit | `export_context_metadata` | `first 12 steps` | 0 |
| truncated_flow | `export_context_metadata` | `depth limit` | 0 |

## Behavior

This flow starts at `export_context_metadata` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

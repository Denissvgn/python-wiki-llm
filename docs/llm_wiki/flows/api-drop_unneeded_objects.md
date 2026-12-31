# drop_unneeded_objects

**Entry point:** `drop_unneeded_objects` (`api`)
**Source:** [wiki_commits](../modules/wiki_commits.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [filesystem_guard](../modules/filesystem_guard.md), [host](../modules/host.md), [immutable](../modules/immutable.md), and 28 more

**Complete modules touched:**

- [canonical_json](../modules/canonical_json.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [host](../modules/host.md)
- [immutable](../modules/immutable.md)
- [integrations](../modules/integrations.md)
- [io](../modules/io.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_graph](../modules/knowledge_graph.md)
- [knowledge_index](../modules/knowledge_index.md)
- [knowledge_kinds](../modules/knowledge_kinds.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_packs](../modules/knowledge_packs.md)
- [knowledge_reuse_format](../modules/knowledge_reuse_format.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [knowledge_validators](../modules/knowledge_validators.md)
- [maintenance_evidence](../modules/maintenance_evidence.md)
- [maintenance_projection](../modules/maintenance_projection.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_shapes](../modules/maintenance_shapes.md)
- [maintenance_state](../modules/maintenance_state.md)
- [manifest_storage](../modules/manifest_storage.md)
- [markdown_sections](../modules/markdown_sections.md)
- [section_ownership](../modules/section_ownership.md)
- [sync_manifest](../modules/sync_manifest.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_surface](../modules/wiki_surface.md)
- [wiki_write_basis](../modules/wiki_write_basis.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as drop_unneeded_objects
    participant p1 as _absolute_path
    participant p2 as storage_writer_lock
    participant p3 as _committed_inputs
    participant p4 as _content
    participant p5 as unlink_guarded_bytes
    participant p6 as is_storage_path
    participant p7 as load_knowledge_state
    participant p8 as _unlink_guarded_bytes
    participant p9 as first_unsafe_path_component
    participant p10 as validated_artifact_bytes
    participant p11 as governance_lock
    participant p12 as validate_maintenance_prose
    participant p13 as _governance_lock_root
    participant p14 as guard_maintenance_owner
    participant p15 as captured_semantic_sections
    participant p16 as move_windows_path_write_through
    participant p17 as _load_once
    participant p18 as _restore_posix_quarantined_entry
    participant p19 as repository_metadata
    participant p20 as _read_artifact
    participant p21 as attributes
    participant p22 as validate_surface_index_bytes
    participant p23 as _issue_from_artifact_error
    participant p24 as load_adoption_marker
    participant p25 as SyncManifest.load
    participant p26 as _current_markdown
    participant p27 as observe_page_sections
    participant p28 as _load_manifest
    participant p29 as Path (src/llm_wiki_cli/services….py:drop_unneeded_objects)
    participant p30 as _OBJECT_NAME.fullmatch
    p0->>p1: _absolute_path
    p0->>p2: storage_writer_lock
    p0->>p3: _committed_inputs
    p0->>p4: _content
    p0->>p5: unlink_guarded_bytes
    p0->>p6: is_storage_path
    p3->>p7: load_knowledge_state
    p5->>p8: _unlink_guarded_bytes
    p1->>p9: first_unsafe_path_component
    p3->>p10: validated_artifact_bytes
    p2->>p11: governance_lock
    p3->>p12: validate_maintenance_prose
    p11->>p13: _governance_lock_root
    p7->>p14: guard_maintenance_owner
    p12->>p15: captured_semantic_sections
    p8->>p16: move_windows_path_write_through
    p7->>p17: _load_once
    p8->>p18: _restore_posix_quarantined_entry
    p13->>p19: repository_metadata
    p17->>p20: _read_artifact
    p14->>p21: attributes
    p17->>p22: validate_surface_index_bytes
    p17->>p23: _issue_from_artifact_error
    p14->>p24: load_adoption_marker
    p14->>p25: SyncManifest.load
    p17->>p26: _current_markdown
    p15->>p27: observe_page_sections
    p17->>p28: _load_manifest
    p0-->>p29: Path (src/llm_wiki_cli/services….py:drop_unneeded_objects)(wiki_dir)
    p6-->>p30: _OBJECT_NAME.fullmatch(relative)
```

> Call sequence diagram shows 30 of 1026 interactions; 996 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 338 (337 omitted); unresolved 1 of 200 (199 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/knowledge_storage_io.py:_absolute_path` | 2 | - | external | 4 |
| `src/llm_wiki_engine/io.py:first_unsafe_path_component` | 5 | - | external | 19 |
| `src/llm_wiki_engine/io.py:first_unsafe_path_component` | 5 | - | unresolved | 6 |
| `src/llm_wiki_engine/io.py:first_unsafe_path_component` | 5 | [src/llm_wiki_engine/host.py](../modules/host.md) | internal | 1 |
| `src/llm_wiki_engine/host.py:current_host` | 12 | - | unresolved | 1 |
| `src/llm_wiki_engine/knowledge_storage_io.py:_absolute_path` | 2 | [src/llm_wiki_engine/knowledge_storage.py](../modules/knowledge_storage.md) | internal | 1 |
| `src/llm_wiki_engine/knowledge_storage_io.py:_absolute_path` | 2 | - | unresolved | 3 |
| `src/llm_wiki_engine/maintenance_protocol.py:storage_writer_lock` | 40 | [src/llm_wiki_engine/knowledge_storage_io.py](../modules/knowledge_storage_io.md) | internal | 1 |
> Omission summary shows 8 of 235 groups; 227 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 489; effect analysis evaluated: 279, partial: 29, unavailable: 181. Counts include steps omitted from the displayed trace.

Collector observations for 308 source steps with known totals: observed: 2296, emitted: 2037, omitted: 259. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `drop_unneeded_objects` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_absolute_path` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `first_unsafe_path_component` | `available` | `evaluated` | `available` | `14` | `14` | `0` |
| `Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.fspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.path.abspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `lexical.is_absolute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `current_host().cwd` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `current_host` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. drop_unneeded_objects"]
    s2["2. _absolute_path"]
    s3["3. Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)"]
    s4["4. os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)"]
    s5["5. first_unsafe_path_component"]
    s6["6. Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)"]
    s7["7. os.fspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)"]
    s8["8. Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)"]
    s9["9. os.path.abspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)"]
    s10["10. lexical.is_absolute"]
    s11["11. current_host().cwd"]
    s12["12. current_host"]
    s1 -->|"_absolute_path(Path(...))"| s2
    s2 -. "Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)(os.path.abspath(...))" .-> s3
    s2 -. "os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)(path)" .-> s4
    s2 -->|"first_unsafe_path_component(path)"| s5
    s5 -. "Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)(os.fspath(...))" .-> s6
    s5 -. "os.fspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)(path)" .-> s7
    s5 -. "Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)(os.path.abspath(...))" .-> s8
    s5 -. "os.path.abspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)(lexical)" .-> s9
    s5 -. "lexical.is_absolute(data not statically known)" .-> s10
    s5 -. "current_host().cwd(data not statically known)" .-> s11
    s5 -->|"current_host(data not statically known)"| s12
    b0["mutation pending_parts.pop"]
    s5 -. "mutation pending_parts.pop" .-> b0
    click s1 "../modules/wiki_commits.md"
    click s2 "../modules/knowledge_storage_io.md"
    click s5 "../modules/io.md"
    click s12 "../modules/host.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `drop_unneeded_objects` | `wiki_dir: str \| Path`, `names: Iterable[str]` | - | - | - |
| `_absolute_path` | `path: Path` | - | - | `path` |
| `Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | - | - | - | - |
| `os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path)` | - | - | - | - |
| `first_unsafe_path_component` | `path: str \| Path`, `trusted_symlink_uids: Set[int] \| None`, `trusted_symlink_owner: Callable[[Path], bool] \| None` | `stat`, `os` | - | `lexical`, `None`, `current`, `current`, `current`, `current`, `current`, `None` |
| `Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | - | - | - | - |
| `os.fspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | - | - | - | - |
| `Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | - | - | - | - |
| `os.path.abspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component)` | - | - | - | - |
| `lexical.is_absolute` | - | - | - | - |
| `current_host().cwd` | - | - | - | - |
| `current_host` | - | `_DEFAULT` | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| drop_unneeded_objects | _absolute_path | 1042 | `_absolute_path(Path(...))` |
| _absolute_path | Path (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path) | 49 | `Path(os.path.abspath(...))` |
| _absolute_path | os.path.abspath (src/llm_wiki_engine/knowl…rage_io.py:_absolute_path) | 49 | `os.path.abspath(path)` |
| _absolute_path | first_unsafe_path_component | 50 | `first_unsafe_path_component(path)` |
| first_unsafe_path_component | Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component) | 52 | `Path(os.fspath(...))` |
| first_unsafe_path_component | os.fspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component) | 52 | `os.fspath(path)` |
| first_unsafe_path_component | Path (src/llm_wiki_engine/io.py…rst_unsafe_path_component) | 60 | `Path(os.path.abspath(...))` |
| first_unsafe_path_component | os.path.abspath (src/llm_wiki_engine/io.py…rst_unsafe_path_component) | 60 | `os.path.abspath(lexical)` |
| first_unsafe_path_component | lexical.is_absolute | 61 | `lexical.is_absolute(data not statically known)` |
| first_unsafe_path_component | current_host().cwd | 67 | `current_host().cwd(data not statically known)` |
| first_unsafe_path_component | current_host | 67 | `current_host(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `pending_parts.pop` | `first_unsafe_path_component` | 72 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_absolute_path` | `os.path.abspath` | 49 |
| external_call | `first_unsafe_path_component` | `os.fspath` | 52 |
| external_call | `first_unsafe_path_component` | `os.path.abspath` | 60 |
| unresolved_call | `first_unsafe_path_component` | `lexical.is_absolute` | 61 |
| unresolved_call | `first_unsafe_path_component` | `current_host().cwd` | 67 |
| step_limit | `drop_unneeded_objects` | `first 12 steps` | 0 |
| truncated_flow | `drop_unneeded_objects` | `depth limit` | 0 |

## Behavior

This flow starts at `drop_unneeded_objects` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# lost_state_files

**Entry point:** `lost_state_files` (`api`)
**Source:** [wiki_commits](../modules/wiki_commits.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [filesystem_guard](../modules/filesystem_guard.md), [host](../modules/host.md), [immutable](../modules/immutable.md), and 23 more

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
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_state](../modules/maintenance_state.md)
- [manifest_storage](../modules/manifest_storage.md)
- [section_ownership](../modules/section_ownership.md)
- [sync_manifest](../modules/sync_manifest.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_surface](../modules/wiki_surface.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as lost_state_files
    participant p1 as _has_hash
    participant p2 as _removed_objects
    participant p3 as is_same_text
    participant p4 as _damaged_objects
    participant p5 as _recorded_hashes
    participant p6 as _stored_objects
    participant p7 as load_knowledge_state
    participant p8 as stored_object_paths
    participant p9 as guard_maintenance_owner
    participant p10 as _load_once
    participant p11 as _absolute_path
    participant p12 as _read_artifact
    participant p13 as attributes
    participant p14 as validate_surface_index_bytes
    participant p15 as _issue_from_artifact_error
    participant p16 as load_adoption_marker
    participant p17 as SyncManifest.load
    participant p18 as _current_markdown
    participant p19 as _load_manifest
    participant p20 as validate_knowledge_artifacts
    participant p21 as _marker_issues
    participant p22 as _live_governance_issues
    participant p23 as provider
    participant p24 as _decode_json_object
    participant p25 as _validator_identity
    participant p26 as _validate_surface_payload
    participant p27 as _storage_validator_identity
    participant p28 as first_unsafe_path_component
    participant p29 as set (src/llm_wiki_cli/services…mmits.py:lost_state_files)
    participant p30 as commits.file (src/llm_wiki_cli/services…mmits.py:lost_state_files)
    p0->>p1: _has_hash
    p0->>p2: _removed_objects
    p0->>p3: is_same_text
    p0->>p4: _damaged_objects
    p0->>p5: _recorded_hashes
    p0->>p6: _stored_objects
    p2->>p7: load_knowledge_state
    p4->>p8: stored_object_paths
    p7->>p9: guard_maintenance_owner
    p7->>p10: _load_once
    p9->>p11: _absolute_path
    p10->>p12: _read_artifact
    p9->>p13: attributes
    p10->>p14: validate_surface_index_bytes
    p10->>p15: _issue_from_artifact_error
    p9->>p16: load_adoption_marker
    p9->>p17: SyncManifest.load
    p10->>p18: _current_markdown
    p10->>p19: _load_manifest
    p10->>p20: validate_knowledge_artifacts
    p10->>p21: _marker_issues
    p10->>p22: _live_governance_issues
    p13->>p23: provider
    p14->>p24: _decode_json_object
    p20->>p25: _validator_identity
    p14->>p26: _validate_surface_payload
    p20->>p27: _storage_validator_identity
    p11->>p28: first_unsafe_path_component
    p0-->>p29: set (src/llm_wiki_cli/services…mmits.py:lost_state_files)(...)
    p0-->>p30: commits.file (src/llm_wiki_cli/services…mmits.py:lost_state_files)(MANIFEST_FILENAME)
```

> Call sequence diagram shows 30 of 793 interactions; 763 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 226 (225 omitted); unresolved 1 of 175 (174 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/wiki_commits.py:_recorded_hashes` | 2 | - | external | 3 |
| `src/llm_wiki_cli/services/wiki_commits.py:_recorded_hashes` | 2 | - | unresolved | 2 |
| `src/llm_wiki_cli/services/wiki_commits.py:lost_state_files` | 1 | - | unresolved | 11 |
| `src/llm_wiki_cli/services/wiki_commits.py:_has_hash` | 10 | [src/llm_wiki_engine/canonical_json.py](../modules/canonical_json.md) | internal | 2 |
| `src/llm_wiki_engine/canonical_json.py:sha256_digest` | 11 | - | unresolved | 1 |
| `src/llm_wiki_engine/canonical_json.py:sha256_digest` | 11 | - | external | 1 |
| `src/llm_wiki_cli/services/wiki_commits.py:_has_hash` | 10 | [src/llm_wiki_cli/services/wiki_commits.py](../modules/wiki_commits.md) | internal | 1 |
| `src/llm_wiki_cli/services/wiki_commits.py:_with_plain_line_ends` | 15 | - | unresolved | 1 |
> Omission summary shows 8 of 180 groups; 172 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 393; effect analysis evaluated: 223, partial: 25, unavailable: 145. Counts include steps omitted from the displayed trace.

Collector observations for 248 source steps with known totals: observed: 1714, emitted: 1545, omitted: 169. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `lost_state_files` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_recorded_hashes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `json.loads (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commits.file (src/llm_wiki_cli/services…mmits.py:lost_state_files)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `INDEX_FILES.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_has_hash` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `sha256_digest` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `hashlib.sha256(…).hexdigest (src/llm_wiki_engine/canonical_json.py:sha256_digest)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. lost_state_files"]
    s2["2. _recorded_hashes"]
    s3["3. json.loads (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)"]
    s4["4. isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)"]
    s5["5. isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)"]
    s6["6. value.get"]
    s7["7. value.get"]
    s8["8. commits.file (src/llm_wiki_cli/services…mmits.py:lost_state_files)"]
    s9["9. INDEX_FILES.items"]
    s10["10. _has_hash"]
    s11["11. sha256_digest"]
    s12["12. hashlib.sha256(…).hexdigest (src/llm_wiki_engine/canonical_json.py:sha256_digest)"]
    s1 -->|"_recorded_hashes(commits.file(...))"| s2
    s2 -. "json.loads (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)(...)" .-> s3
    s2 -. "isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)(value, dict)" .-> s4
    s2 -. "isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)(value.get(...), int)" .-> s5
    s2 -. "value.get('version')" .-> s6
    s2 -. "value.get('artifact_hashes')" .-> s7
    s1 -. "commits.file (src/llm_wiki_cli/services…mmits.py:lost_state_files)(MANIFEST_FILENAME)" .-> s8
    s1 -. "INDEX_FILES.items(data not statically known)" .-> s9
    s1 -->|"_has_hash(commits.file(...), hashes[...])"| s10
    s10 -->|"sha256_digest(data)"| s11
    s11 -. "hashlib.sha256(…).hexdigest (src/llm_wiki_engine/canonical_json.py:sha256_digest)(data not statically known)" .-> s12
    click s1 "../modules/wiki_commits.md"
    click s2 "../modules/wiki_commits.md"
    click s10 "../modules/wiki_commits.md"
    click s11 "../modules/canonical_json.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `lost_state_files` | `commits: WikiCommits` | `MANIFEST_FILENAME`, `MANIFEST_FILENAME` | `needed[...]` | `{...}`, `{...}`, `...` |
| `_recorded_hashes` | `manifest: bytes \| None` | - | - | `...`, `None` |
| `json.loads (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)` | - | - | - | - |
| `isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)` | - | - | - | - |
| `isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes)` | - | - | - | - |
| `value.get` | - | - | - | - |
| `value.get` | - | - | - | - |
| `commits.file (src/llm_wiki_cli/services…mmits.py:lost_state_files)` | - | - | - | - |
| `INDEX_FILES.items` | - | - | - | - |
| `_has_hash` | `data: bytes \| None`, `expected: str` | - | - | `...` |
| `sha256_digest` | `data: bytes` | - | - | `...` |
| `hashlib.sha256(…).hexdigest (src/llm_wiki_engine/canonical_json.py:sha256_digest)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| lost_state_files | _recorded_hashes | 827 | `_recorded_hashes(commits.file(...))` |
| _recorded_hashes | json.loads (src/llm_wiki_cli/services…mmits.py:_recorded_hashes) | 815 | `json.loads(...)` |
| _recorded_hashes | isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes) | 816 | `isinstance(value, dict)` |
| _recorded_hashes | isinstance (src/llm_wiki_cli/services…mmits.py:_recorded_hashes) | 816 | `isinstance(value.get(...), int)` |
| _recorded_hashes | value.get | 816 | `value.get('version')` |
| _recorded_hashes | value.get | 816 | `value.get('artifact_hashes')` |
| lost_state_files | commits.file (src/llm_wiki_cli/services…mmits.py:lost_state_files) | 827 | `commits.file(MANIFEST_FILENAME)` |
| lost_state_files | INDEX_FILES.items | 828 | `INDEX_FILES.items(data not statically known)` |
| lost_state_files | _has_hash | 828 | `_has_hash(commits.file(...), hashes[...])` |
| _has_hash | sha256_digest | 802 | `sha256_bytes(data)` |
| sha256_digest | hashlib.sha256(…).hexdigest (src/llm_wiki_engine/canonical_json.py:sha256_digest) | 56 | `hashlib.sha256(data).hexdigest(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_recorded_hashes` | `json.loads` | 815 |
| external_call | `_recorded_hashes` | `isinstance` | 816 |
| unresolved_call | `_recorded_hashes` | `value.get` | 816 |
| unresolved_call | `lost_state_files` | `commits.file` | 827 |
| unresolved_call | `lost_state_files` | `INDEX_FILES.items` | 828 |
| unresolved_call | `sha256_digest` | `hashlib.sha256(data).hexdigest` | 56 |
| step_limit | `lost_state_files` | `first 12 steps` | 0 |
| truncated_flow | `lost_state_files` | `depth limit` | 0 |

## Behavior

This flow starts at `lost_state_files` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

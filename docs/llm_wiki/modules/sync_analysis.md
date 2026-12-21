# sync_analysis Module

**Path:** `src/llm_wiki_cli/services/sync_analysis.py`

## Description

Read-only source/manifest diff analysis shared by sync and lint.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `_module_name_from_path`, `_page_name_for_entity`, `_page_name_for_module`, `build_entity_occurrence_page_map`, `build_entity_page_map`, `build_module_page_map` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.knowledge_evidence` | `hash_file`, `semantic_hash_for_file` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest` |
| `llm_wiki_engine.sync_ownership` | `SyncOwnershipError` |
| `llm_wiki_engine.validation` | `is_portable_path_component`, `portable_path_key` |
| `pathlib` | `Path` |
| `typing` | `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/bootstrap_runtime.py"]
    n1["src/llm_wiki_cli/services/drift_ownership.py"]
    n2["src/llm_wiki_cli/services/drift_sections.py"]
    n3["src/llm_wiki_cli/services/drift_view_projection.py"]
    n4["src/llm_wiki_cli/services/lint_service.py"]
    n5["src/llm_wiki_cli/services/sync_analysis.py"]
    n6["src/llm_wiki_cli/services/sync_runtime.py"]
    n7["src/llm_wiki_cli/services/sync_transitions.py"]
    n8["src/llm_wiki_engine/knowledge_evidence.py"]
    n9["src/llm_wiki_engine/sync_manifest.py"]
    n10["src/llm_wiki_engine/sync_ownership.py"]
    n11["src/llm_wiki_engine/validation.py"]
    n0 --> n9
    n0 --> n11
    n1 --> n5
    n1 --> n8
    n1 --> n9
    n1 --> n11
    n2 --> n5
    n2 --> n9
    n2 --> n11
    n3 --> n0
    n3 --> n2
    n3 --> n5
    n3 --> n9
    n3 --> n11
    n4 --> n0
    n4 --> n5
    n4 --> n9
    n4 --> n11
    n5 --> n0
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n6 --> n0
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n11
    n7 --> n0
    n7 --> n5
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n7 --> n11
    n8 --> n11
    n9 --> n8
    n9 --> n11
    click n0 "../modules/bootstrap_runtime.md"
    click n1 "../modules/drift_ownership.md"
    click n2 "../modules/drift_sections.md"
    click n3 "../modules/drift_view_projection.md"
    click n4 "../modules/lint_service.md"
    click n5 "../modules/sync_analysis.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_transitions.md"
    click n8 "../modules/knowledge_evidence.md"
    click n9 "../modules/sync_manifest.md"
    click n10 "../modules/sync_ownership.md"
    click n11 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_ownership](../modules/drift_ownership.md) |
| Inbound | [drift_sections](../modules/drift_sections.md) |
| Inbound | [drift_view_projection](../modules/drift_view_projection.md) |
| Inbound | [lint_service](../modules/lint_service.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [sync_transitions](../modules/sync_transitions.md) |
| Outbound | [bootstrap_runtime](../modules/bootstrap_runtime.md) |
| Outbound | [knowledge_evidence](../modules/knowledge_evidence.md) |
| Outbound | [sync_manifest](../modules/sync_manifest.md) |
| Outbound | [sync_ownership](../modules/sync_ownership.md) |
| Outbound | [validation](../modules/validation.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_RecordedEntityPages](../entities/RecordedEntityPages.md) | 43 | — | — |
| [SyncDiff](../entities/SyncDiff.md) | 135 | — | Categorised difference between a persisted manifest and live inventory. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_ownership_error` | `(owner: EntityOwner, reason: str) -> SyncOwnershipError` | — | — |
| `_validated_recorded_page` | `(owner: EntityOwner, page: object) -> str` | — | — |
| `_recorded_entity_pages` | `(manifest: SyncManifest) -> _RecordedEntityPages` | — | Reconcile explicit ownership before considering any legacy fallback. |
| `compute_sync_diff` | `(manifest: SyncManifest, inventory: dict, src_dir: str, *, entity_page_cache: dict[tuple[str, str], str] \| None = None, module_page_map: dict[str, str] \| None = None, source_content_hashes: Mapping[str, str] \| None = None) -> SyncDiff` | — | Compare a managed manifest with one live structural inventory. |

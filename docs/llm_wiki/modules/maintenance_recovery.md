# maintenance_recovery Module

**Path:** `src/llm_wiki_engine/maintenance_recovery.py`

## Description

Complete maintenance recovery catalogs backed by immutable deduplicated bytes.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_governance` | `governance_lock` |
| `.knowledge_storage` | `MAX_EXPANDED_BYTES`, `canonical_bytes`, `digest` |
| `.knowledge_storage_io` | `_absolute_path`, `read_guarded` |
| `.maintenance_protocol` | `MaintenanceProtocolError` |
| `.maintenance_state` | `validate_maintenance_adoption`, `validate_maintenance_adoption` |
| `.paths` | `render_shell_command` |
| `.storage_spool` | `ByteSpool` |
| `__future__` | `annotations` |
| `collections.abc` | `Mapping` |
| `contextlib` | `contextmanager` |
| `json` | `json` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_guarded_bytes`, `ensure_guarded_directory`, `fresh_no_follow_stat`, `remove_guarded_tree`, `unlink_guarded_bytes` |
| `llm_wiki_engine.request_json` | `_pairs`, `_constant` |
| `llm_wiki_engine.validation` | `is_portable_relative_path` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `time` | `time` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/maintenance_service.py"]
    n1["src/llm_wiki_engine/filesystem_guard.py"]
    n2["src/llm_wiki_engine/knowledge_governance.py"]
    n3["src/llm_wiki_engine/knowledge_storage.py"]
    n4["src/llm_wiki_engine/knowledge_storage_io.py"]
    n5["src/llm_wiki_engine/maintenance_protocol.py"]
    n6["src/llm_wiki_engine/maintenance_recovery.py"]
    n7["src/llm_wiki_engine/maintenance_state.py"]
    n8["src/llm_wiki_engine/paths.py"]
    n9["src/llm_wiki_engine/request_json.py"]
    n10["src/llm_wiki_engine/storage_spool.py"]
    n11["src/llm_wiki_engine/validation.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n9
    n0 --> n11
    n2 --> n11
    n4 --> n1
    n4 --> n3
    n4 --> n11
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n9
    n5 --> n10
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n7 --> n3
    n7 --> n11
    n10 --> n3
    click n0 "../modules/maintenance_service.md"
    click n1 "../modules/filesystem_guard.md"
    click n2 "../modules/knowledge_governance.md"
    click n3 "../modules/knowledge_storage.md"
    click n4 "../modules/knowledge_storage_io.md"
    click n5 "../modules/maintenance_protocol.md"
    click n6 "../modules/maintenance_recovery.md"
    click n7 "../modules/maintenance_state.md"
    click n8 "../modules/paths.md"
    click n9 "../modules/request_json.md"
    click n10 "../modules/storage_spool.md"
    click n11 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [maintenance_service](../modules/maintenance_service.md) |
| Inbound | [maintenance_protocol](../modules/maintenance_protocol.md) |
| Outbound | [filesystem_guard](../modules/filesystem_guard.md) |
| Outbound | [knowledge_governance](../modules/knowledge_governance.md) |
| Outbound | [knowledge_storage](../modules/knowledge_storage.md) |
| Outbound | [knowledge_storage_io](../modules/knowledge_storage_io.md) |
| Outbound | [maintenance_protocol](../modules/maintenance_protocol.md) |
| Outbound | [maintenance_state](../modules/maintenance_state.md) |
| Outbound | [paths](../modules/paths.md) |
| Outbound | [request_json](../modules/request_json.md) |
| Outbound | [storage_spool](../modules/storage_spool.md) |
| Outbound | [validation](../modules/validation.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_portable_name` | `(value)` | — | — |
| `_invalid` | `(message)` | — | — |
| `_owner` | `(owner_root, marker)` | — | — |
| `recovery_catalog_key` | `(owner_root, marker, file_hashes: Mapping[str, str]) -> str` | — | Bind managed directory identity to exact bytes and one wiki/adoption. |
| `_managed_store` | `(root: Path) -> Path \| None` | — | — |
| `_store_lock` | `(store)` | `@contextmanager` | — |
| `_blob_path` | `(root: Path, metadata, logical_hash: str) -> Path` | — | — |
| `_read_json` | `(path: Path, maximum = _MAX_CATALOG_BYTES)` | — | — |
| `_validate_catalog` | `(metadata)` | — | — |
| `_validate_layout` | `(root, metadata)` | — | — |
| `_immutable_write` | `(path: Path, raw: bytes) -> None` | — | — |
| `_encode_catalog` | `(commitments, *, marker, kind, owner_root, blob_store)` | — | — |
| `check_managed_recovery_catalog` | `(commitments, *, marker, kind, owner_root)` | — | Check the exact bytes a managed catalog would occupy without opening its store. |
| `save_recovery_catalog` | `(directory, files: Mapping[str, bytes], *, marker, kind = 'committed', owner_root)` | — | Publish complete file commitments after all exact immutable blobs exist. |
| `load_recovery_catalog` | `(directory, metadata) -> dict[str, bytes]` | — | Verify complete exact bytes before the caller validates their semantics. |
| `_load_recovery_catalog` | `(root, metadata)` | — | — |
| `mark_recovery_complete` | `(preimage_directory, committed_directory) -> None` | — | Positively mark one successfully verified managed publication. |
| `_mark_recovery_complete` | `(preimage_directory, committed_directory)` | — | — |
| `_orphaned_owner` | `(recorded) -> bool` | — | Return whether a recorded owner names a wiki directory that is gone. |
| `retain_recovery_catalogs` | `(store, *, owner_root, marker, newest_committed, keep_successful = 2)` | — | Retire positively completed catalogs of this owner and of vanished owners. |
| `_retain_recovery_catalogs` | `(root, *, owner_root, marker, newest_committed, keep_successful)` | — | — |
| `collect_recovery_blobs` | `(store)` | — | Collect verified unreachable blobs under the shared writer barrier. |
| `_shared_references` | `(root)` | — | — |
| `_collect_recovery_blobs` | `(root)` | — | — |

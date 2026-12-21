# maintenance_recovery Module

**Path:** `src/llm_wiki_engine/maintenance_recovery.py`

## Description

Complete maintenance recovery catalogs backed by immutable deduplicated bytes.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_evidence` | `is_valid_sha256` |
| `.knowledge_governance` | `governance_lock`, `_governance_lock_root` |
| `.knowledge_storage` | `MAX_EXPANDED_BYTES`, `canonical_bytes`, `digest` |
| `.knowledge_storage_io` | `_absolute_path`, `read_guarded` |
| `.maintenance_protocol` | `MaintenanceProtocolError`, `_recovery_parent`, `WikiWriteBasis` |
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
| `stat` | `stat` |
| `time` | `time` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/maintenance_recovery.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/maintenance_recovery.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (11) |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Destinations](../entities/Destinations.md) | 210 | — | Read-only preflight for guarded writes, with one walk per directory. |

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
| `publication_journal` | `(preimage_hash, images) -> bytes` | — | — |
| `_completion` | `(owner, raw, completed_ns)` | — | — |
| `_blocked` | `(path, problem)` | — | — |
| `_check_sidecar` | `(targets: _Destinations, path: Path, owner, catalog: bytes) -> None` | — | Only let a retry replace evidence belonging to this exact generation. |
| `planned_recovery_bytes` | `(root, marker, basis, images) -> int` | — | Verify reused immutable bytes and budget the two catalogs and their journals. |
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

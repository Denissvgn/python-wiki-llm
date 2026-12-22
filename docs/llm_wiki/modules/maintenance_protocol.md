# maintenance_protocol Module

**Path:** `src/llm_wiki_engine/maintenance_protocol.py`

## Description

Immutable adoption detection and guarded maintenance publication basis.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_governance` | `governance_lock`, `governance_lock` |
| `.knowledge_packs` | `PACK_NAME`, `index_path`, `index_page_path` |
| `.knowledge_storage` | `canonical_bytes`, `digest`, `MAX_EXPANDED_BYTES`, `object_path` |
| `.knowledge_storage_io` | `read_guarded`, `_absolute_path` |
| `.layout` | `DEFAULT_LAYOUT` |
| `.maintenance_recovery` | `_MAX_FILES`, `check_managed_recovery_catalog`, `publication_journal`, `save_recovery_catalog`, `recovery_catalog_key`, `mark_recovery_complete`, `retain_recovery_catalogs` |
| `.maintenance_state` | `validate_maintenance_adoption`, `maintenance_state_hash`, `validate_maintenance_state` |
| `.manifest_storage` | `object_path` |
| `.storage_spool` | `ByteSpool` |
| `.sync_manifest` | `SyncManifest` |
| `__future__` | `annotations` |
| `asyncio` | `asyncio` |
| `collections.abc` | `Iterator`, `Mapping`, `MutableMapping` |
| `contextlib` | `contextmanager` |
| `contextvars` | `ContextVar` |
| `dataclasses` | `dataclass`, `field` |
| `json` | `json` |
| `llm_wiki_engine.filesystem_guard` | `ensure_guarded_directory`, `atomic_write_guarded_bytes`, `unlink_guarded_bytes` |
| `llm_wiki_engine.integrations` | `attributes` |
| `llm_wiki_engine.io` | `first_unsafe_path_component` |
| `llm_wiki_engine.progress` | `observed_phase` |
| `llm_wiki_engine.request_json` | `_pairs`, `_constant` |
| `llm_wiki_engine.wiki_write_basis` | `ACTIVE_WRITE_BASIS`, `ACTIVE_WRITE_BASIS`, `ACTIVE_WRITE_BASIS`, `ACTIVE_WRITE_BASIS` |
| `os` | `os` |
| `pathlib` | `Path` |
| `threading` | `threading` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/maintenance_protocol.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/maintenance_protocol.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (25) |
| Outbound | `src` (16) |

> All 40 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [MaintenanceProtocolError](../entities/MaintenanceProtocolError.md) | 40 | `ValueError` | — |
| [_StorageStagingAuthority](../entities/StorageStagingAuthority.md) | 220 | — | — |
| [WikiWriteBasis](../entities/WikiWriteBasis.md) | 242 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_identity` | `()` | — | — |
| `storage_writer_lock` | `(wiki_dir: str \| Path) -> Iterator[None]` | `@contextmanager` | Reuse only the same verified operation's non-reentrant storage lock. |
| `governance_writer_lock` | `(wiki_dir: str \| Path) -> Iterator[None]` | `@contextmanager` | — |
| `load_adoption_marker` | `(wiki_dir: str \| Path) -> dict \| None` | — | — |
| `guard_maintenance_owner` | `(wiki_dir: str \| Path, manifest = None)` | — | Never seed or repair an adopted wiki whose durable authority was lost. |
| `_wiki_files` | `(wiki_dir: str \| Path, *, include_transient = False)` | — | — |
| `snapshot_wiki` | `(wiki_dir: str \| Path, *, include_transient: bool = False) -> dict[str, bytes]` | — | — |
| `_capture_spooled_wiki` | `(root: Path, spool: ByteSpool) -> None` | `@observed_phase('maintenance_snapshot')` | — |
| `captured_wiki_files` | `(root: Path)` | `@contextmanager` | — |
| `check_planned_recovery` | `(root, plan, basis, additional_writes)` | — | Size the live preimage and proposed final catalog before any live write. |
| `_hash_addressed_storage` | `(relative: str, content: bytes) -> bool` | — | — |
| `save_recovery_snapshot` | `(directory: Path, files: Mapping[str, bytes], *, marker: dict \| None, kind = 'committed', owner_root: Path \| None = None)` | `@observed_phase('maintenance_recovery')` | — |
| `_recovery_parent` | `(root: Path) -> Path` | — | Resolve regular Git metadata and linked-worktree common dirs guardedly. |
| `_recovery_directory` | `(root: Path, files: Mapping[str, bytes], marker = None) -> Path` | — | — |
| `maintenance_write_operation` | `(wiki_dir: str \| Path, *, dry_run = False, recovery_dir: Path \| None = None)` | `@contextmanager` | Hold locks from capture to publication; adopted writes retain preimages. |
| `unlink_maintenance_page` | `(path: Path) -> None` | — | Delete managed prose against the operation's captured exact preimage. |

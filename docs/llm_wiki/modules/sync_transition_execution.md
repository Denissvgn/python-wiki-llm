# sync_transition_execution Module

**Path:** `src/llm_wiki_engine/sync_transition_execution.py`

## Description

Guarded execution of source-page moves, with retained failure recovery data.

## Imports

| Source | Symbols |
|--------|---------|
| `.layout` | `DEFAULT_LAYOUT` |
| `.maintenance_evidence` | `missing_preimage_message` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterator` |
| `contextlib` | `contextmanager` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_guarded_bytes`, `atomic_write_private_bytes`, `ensure_guarded_directory`, `guarded_tree_manifest`, `remove_guarded_tree`, `unlink_guarded_bytes` |
| `llm_wiki_engine.host` | `emit` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession`, `read_guarded` |
| `llm_wiki_engine.markdown_sections` | `normalize_markdown` |
| `llm_wiki_engine.paths` | `display_project_path`, `render_shell_command` |
| `llm_wiki_engine.protected_artifacts` | `ProtectedArtifactStore` |
| `llm_wiki_engine.sync_ownership` | `PageTransitionError` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `os` | `os` |
| `pathlib` | `Path` |
| `stat` | `stat` |
| `typing` | `Any` |
| `uuid` | `uuid` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/sync_transition_execution.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/sync_transition_execution.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (2) |
| Outbound | `src` (11) |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PageTransitionExecution](../entities/PageTransitionExecution.md) | 154 | — | Keep rename originals until the surrounding generation/commit succeeds. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `preview_maintenance_preimages` | `(live_wiki: Path, staged_wiki: Path, plan, *, max_bytes: int = MAX_EXPANDED_BYTES, guarded_pages: frozenset[str] = frozenset(), maintenance_state = None) -> Iterator[dict[str, bytes]]` | `@contextmanager` | Verify the prior owners' live Markdown before and after simulating their transfer. |
| `_missing_page_error` | `(message, item, maintenance_state, live_wiki)` | — | — |
| `_capture_preview_page` | `(live, staged_root, relative, description, max_bytes)` | — | — |
| `_bounded_page_digest` | `(path: Path, size: int)` | — | Hash a regular file at its expected size, holding at most one chunk and its identity. |
| `assert_no_pending_page_moves` | `(wiki_dir: Path) -> None` | — | — |
| `_decode` | `(content: bytes) -> str` | — | — |

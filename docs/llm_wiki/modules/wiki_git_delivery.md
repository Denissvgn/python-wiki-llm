# wiki_git_delivery Module

**Path:** `src/llm_wiki_cli/services/wiki_git_delivery.py`

## Description

Read-only completeness of an owned native snapshot under effective Git policy.

## Imports

| Source | Symbols |
|--------|---------|
| `.team` | `TeamConfigError`, `load_team_config`, `team_config_path`, `wiki_ownership`, `TeamConfigError`, `load_team_config`, `wiki_ownership` |
| `.wiki_git_policy` | `_git_environment`, `classify_wiki_git_policy`, `WikiGitDisposition` |
| `__future__` | `annotations` |
| `collections.abc` | `Callable`, `Collection`, `Mapping` |
| `contextlib` | `suppress` |
| `dataclasses` | `dataclass` |
| `hashlib` | `hashlib` |
| `io` | `BufferedReader` |
| `llm_wiki_engine.host` | `current_host` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_governance` | `GOVERNANCE_FILENAME` |
| `llm_wiki_engine.knowledge_loader` | `KnowledgeLoadResult` |
| `llm_wiki_engine.knowledge_storage` | `GIT_FAILURE_BYTES`, `GIT_WARNING_BYTES`, `MAX_EXPANDED_BYTES`, `MAX_READ_OBJECTS`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_diagnostics` | `GIT_SECONDS`, `_git`, `_git_call`, `inspect_git_range`, `nearly_reached`, `storage_capacity` |
| `llm_wiki_engine.knowledge_storage_io` | `_absolute_path`, `StorageReadSession` |
| `llm_wiki_engine.knowledge_storage_lifecycle` | `_committed_inputs` |
| `llm_wiki_engine.maintenance_protocol` | `ADOPTION_FILENAME` |
| `llm_wiki_engine.validation` | `is_portable_relative_path` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `threading` | `Event`, `Thread` |
| `time` | `monotonic` |
| `typing` | `Any`, `NamedTuple`, `cast` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/wiki_git_delivery.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/wiki_git_delivery.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (12) |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitDelivery](../entities/GitDelivery.md) | 47 | — | Explicit outgoing commits for a handoff, separate from ordinary sync. |
| [_RequiredSnapshot](../entities/RequiredSnapshot.md) | 54 | `NamedTuple` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_command` | `(root: Path, arguments: list[str], *, data: bytes \| None = None, maximum: int = MAX_GIT_METADATA_BYTES) -> tuple[int, bytes]` | — | — |
| `_ignored` | `(root: Path, paths: list[str]) -> set[str]` | — | — |
| `_cached_paths` | `(root: Path, tree: str, entries: _IndexEntries) -> set[bytes]` | — | Return real additions and changes relative to a tree, with no worktree diff. |
| `_index` | `(root: Path, *, staged: bool = False) -> _Index` | — | — |
| `_unreadable` | `(message: str) -> KnowledgeStorageError` | — | — |
| `_read_blobs` | `(root: Path, identities: Collection[bytes], visit: Callable[[bytes, bytes, bytes \| None], None], keep: Mapping[bytes, int]) -> None` | — | Pass each staged object to *visit*: its ID, the SHA-256 of its content, and the content or None. |
| `_require_absent_authority` | `(root: Path, paths: set[str]) -> None` | — | — |
| `_require_local_objects` | `(root: Path) -> None` | — | — |
| `_same_markdown` | `(staged: bytes, current: bytes) -> bool` | — | Compare two pages without their line endings, which Git can change. |
| `_staged` | `(root: Path, expected: Mapping[str, bytes], markdown: set[str], absent: set[str], *, index: _Index \| None = None)` | — | — |
| `_check_limit` | `(quantity: str, actual: int, limit: int = 0) -> None` | — | — |
| `_delivery_name` | `(path: str) -> str` | — | — |
| `_assets` | `(state: KnowledgeLoadResult) -> set[str]` | — | — |
| `_required_snapshot` | `(prefix: Path, state: KnowledgeLoadResult, session: StorageReadSession) -> _RequiredSnapshot` | — | Read each referenced asset in the same bounded session as native files. |
| `_head` | `(repository: Path) -> str \| None` | — | — |
| `_proposal_index` | `(repository: Path, head: str \| None, *, staged: bool) -> _Index` | — | — |
| `_outgoing_blobs` | `(repository: Path, head: str, entries: _IndexEntries) -> frozenset[bytes]` | — | Include added and changed blobs even when outside the wiki. |
| `_check_blob` | `(name: str, size: int, warnings: list[str]) -> None` | — | — |
| `_capacity_warnings` | `(state: KnowledgeLoadResult, sizes: list[int], *, count_files: bool) -> list[str]` | — | — |
| `_check_handoff` | `(repository: Path, prefix: Path, session: StorageReadSession, snapshot: _RequiredSnapshot, index: _Index, delivery: GitDelivery, warnings: list[str]) -> None` | — | — |
| `_check_proposal` | `(live: Path, state: KnowledgeLoadResult, session: StorageReadSession, delivery: GitDelivery \| None) -> tuple[str, ...]` | — | — |
| `check_proposed_delivery` | `(live_wiki: str \| Path, state: KnowledgeLoadResult, session: StorageReadSession, *, delivery: GitDelivery \| None = None) -> tuple[str, ...]` | — | Check a private proposal against the live target's Git policy without writes. |
| `inspect_wiki_git_delivery` | `(wiki_dir: str \| Path, *, staged: bool = False) -> dict[str, Any]` | — | Check every required native file; an explicit staged check gates handoff. |
| `current_branch` | `(root: str \| Path = '.') -> str \| None` | — | Return the checked-out branch name, or ``None`` when HEAD is detached. |
| `ownership_write_refusal` | `(root: str \| Path = '.') -> str \| None` | — | Explain why this checkout may not write generated wiki state. |
| `inspect_branch_wiki_changes` | `(wiki_dir: str \| Path, *, base: str, branch: str \| None = None, root: str \| Path = '.') -> dict[str, Any]` | — | Report generated wiki paths a branch changed since ``base``. |

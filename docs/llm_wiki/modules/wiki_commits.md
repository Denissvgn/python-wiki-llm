# wiki_commits Module

**Path:** `src/llm_wiki_cli/services/wiki_commits.py`

## Description

What the commits of a repository know about its wiki.

A merge leaves the index files of one branch and the pages of both. Git still
has the complete state of each side. Every index file that comes back from
there has to have exactly the content that the manifest names.

## Imports

| Source | Symbols |
|--------|---------|
| `.described_pages` | `declaration`, `page_declaration` |
| `.merge_conflicts` | `has_open_conflict`, `is_choice` |
| `.unfinished_merges` | `Branch`, `Merge`, `commits_with_states`, `open_operation`, `unfinished_merges` |
| `.wiki_git_policy` | `_git_environment` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterable`, `Iterator`, `Mapping`, `Sequence`, `Set` |
| `contextlib` | `suppress` |
| `dataclasses` | `dataclass`, `field` |
| `functools` | `cached_property` |
| `hashlib` | `hashlib` |
| `itertools` | `chain` |
| `json` | `json` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_guarded_bytes`, `ensure_guarded_directory`, `unlink_guarded_bytes` |
| `llm_wiki_engine.knowledge_evidence` | `sha256_bytes` |
| `llm_wiki_engine.knowledge_loader` | `load_knowledge_state` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES`, `ROOT_FILENAME`, `decode_bytes` |
| `llm_wiki_engine.knowledge_storage_diagnostics` | `_git` |
| `llm_wiki_engine.knowledge_storage_io` | `KnowledgeStorageError`, `_absolute_path`, `read_guarded` |
| `llm_wiki_engine.knowledge_storage_lifecycle` | `_committed_inputs`, `is_storage_path`, `stored_object_paths` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.maintenance_protocol` | `ADOPTION_FILENAME`, `governance_writer_lock`, `storage_writer_lock` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME`, `ManifestPageSource`, `SyncManifest` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME` |
| `pathlib` | `Path` |
| `re` | `re` |
| `tempfile` | `tempfile` |
| `typing` | `NamedTuple` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/wiki_commits.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/wiki_commits.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (7) |
| Outbound | `src` (17) |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Automatic](../entities/Automatic.md) | 58 | — | What Git makes of the wiki in a merge, before anybody has edited it. All versions are identities of Git. |
| [Commit](../entities/Commit.md) | 84 | `NamedTuple` | — |
| [Edit](../entities/Edit.md) | 93 | `NamedTuple` | What somebody has made of a file after a merge. |
| [Change](../entities/wiki_commits_Change.md) | 101 | `NamedTuple` | What a commit has made of a file. |
| [WikiCommits](../entities/WikiCommits.md) | 109 | — | Read files of a wiki as the commits of its repository have them. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_environment` | `() -> dict[str, str]` | — | Return the environment for Git, without what would give the paths in a call another meaning. |
| `is_intact` | `(name: str, data: bytes) -> bool` | — | Whether a stored object of the index has the content that its name stands for. |
| `is_about` | `(owner: ManifestPageSource \| None, source: str, name: str \| None) -> bool` | — | — |
| `_markdown` | `(files: Mapping[str, str]) -> dict[str, str]` | — | — |
| `_blobs` | `(output: bytes) -> dict[str, bytes]` | — | Return the texts that ``git cat-file --batch`` has found, by their identities. |
| `_text` | `(data: bytes) -> str` | — | — |
| `_without_names` | `(text: str) -> str` | — | Return a text with the marks of its conflicts, but without the names of branches and commits behind them. |
| `_with_plain_line_ends` | `(data: bytes) -> bytes` | — | — |
| `is_same_text` | `(left: bytes \| None, right: bytes \| None) -> bool` | — | Whether two files have the same text. A checkout can have other line ends than the commit, as on Windows. |
| `_has_hash` | `(data: bytes \| None, expected: str) -> bool` | — | — |
| `_content` | `(path: Path) -> bytes \| None` | — | — |
| `_recorded_hashes` | `(manifest: bytes \| None) -> Mapping[str, str] \| None` | — | Return the hashes of the index files, unless the manifest itself is damaged. |
| `lost_state_files` | `(commits: WikiCommits) -> dict[str, bytes \| None]` | — | Return what the manifest of the wiki needs and the wiki does not have, because a merge has mixed or removed it. |
| `_damaged_objects` | `(commits: WikiCommits) -> dict[str, bytes \| None]` | — | Return the stored objects that a merge has mixed, or has put into the wrong folder. |
| `_removed_objects` | `(commits: WikiCommits) -> dict[str, bytes]` | — | Return the objects of the current state if a later commit has removed them, for example by reverting the one that had brought them. |
| `last_state_files` | `(commits: WikiCommits) -> dict[str, bytes]` | — | Return the last state of a branch, if the wiki has an earlier one from there. |
| `_stored_objects` | `(commits: WikiCommits, commit: str) -> dict[str, bytes]` | — | Return the stored objects for the state of a commit that the wiki lacks. |
| `state_files` | `(commits: WikiCommits, commit: str, hashes: Mapping[str, str]) -> dict[str, bytes] \| None` | — | Return the index files and stored objects of a commit that the wiki lacks or has with other content. |
| `drop_unneeded_objects` | `(wiki_dir: str \| Path, names: Iterable[str]) -> None` | — | Remove stored objects that came back for one sync and that the wiki does not need any more. |

# change_selection Module

**Path:** `src/llm_wiki_cli/services/change_selection.py`

## Description

Resolves supplied paths, Git ranges, staged changes, and patch file headers into
portable source-relative selections. Patch parsing handles quoted paths and
binary, mode, copy, and rename headers while respecting hunk boundaries.

Shared page mapping uses exact generated module Path and entity Location
provenance to resolve naming collisions and conflicting retained mappings.
Callers can supply already captured page contents to preserve their read basis.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `build_entity_occurrence_page_map`, `build_entity_page_map`, `build_module_page_map` |
| `.extraction_service` | `_git_name_status_paths`, `_partition_snapshot_git_changes` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections.abc` | `Iterable` |
| `dataclasses` | `dataclass` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `llm_wiki_engine.context_request_format` | `portable_path`, `validate_changes` |
| `llm_wiki_engine.host` | `current_host` |
| `llm_wiki_engine.source_selection` | `SOURCE_SELECTION_PATH` |
| `llm_wiki_engine.validation` | `require_portable_relative_path` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `typing` | `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/change_selection.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/change_selection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (21) |
| Outbound | `src` (6) |

> All 27 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitChangeSide](../entities/GitChangeSide.md) | 51 | — | One endpoint entry, with its exact Git and source-relative paths. |
| [GitRangeChange](../entities/GitRangeChange.md) | 62 | — | — |
| [GitRangeSelection](../entities/GitRangeSelection.md) | 69 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `parse_diff_range` | `(diff: str) -> tuple[str, str]` | — | Parse BASE..HEAD with two explicit single-commit expressions. |
| `_range_git` | `(repository: str \| Path, *arguments: str, error: str) -> bytes` | — | — |
| `_resolve_endpoint` | `(repository: str \| Path, endpoint: str, role: str) -> str` | — | — |
| `_portable_diff_path` | `(path: str) -> str` | — | — |
| `_safe_diff_path` | `(path: str) -> str` | — | — |
| `_change_side` | `(path: str, mode: bytes, oid: bytes, source_root: str, controls: frozenset[str]) -> GitChangeSide` | — | — |
| `_parse_diff_changes` | `(output: bytes, oid_length: int, source_root: str, controls: frozenset[str]) -> tuple[GitRangeChange, ...]` | — | — |
| `select_diff_range` | `(repository: str \| Path, diff: str, *, source_root: str = '.', selection_controls: Iterable[str] = ()) -> GitRangeSelection` | — | Compare two pinned trees and retain repository paths outside the source root. |
| `changes_from_args` | `(args) -> dict \| None` | — | — |
| `_git` | `(root, *arguments) -> str` | — | — |
| `source_relative_paths` | `(paths, root, *, prefix = None) -> list[str]` | — | Map repo-relative Git/patch paths through an exact source-root prefix. |
| `select_changes` | `(root, request, *, snapshot = None) -> dict` | — | — |
| `_patch_path` | `(value: str, *, git_prefix: bool = False) -> str \| None` | — | — |
| `_git_patch_header_paths` | `(line: str) -> set[str]` | — | — |
| `patch_paths` | `(text: str) -> list[str]` | — | Read file headers, including binary/mode changes, without reading hunks. |
| `affected_page_map` | `(paths, inventory: Mapping, surface_pages = (), *, page_contents: Mapping[str, str] \| None = None) -> dict[str, list[str]]` | — | Map exact sources to canonical pages; never match ambiguous suffixes. |

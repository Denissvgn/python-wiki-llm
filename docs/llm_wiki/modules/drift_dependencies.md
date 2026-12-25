# drift_dependencies Module

**Path:** `src/llm_wiki_cli/services/drift_dependencies.py`

## Description

Compare verified Python boundary edges and explicitly selected dependency files.

## Imports

| Source | Symbols |
|--------|---------|
| `.change_selection` | `_safe_diff_path` |
| `.dependencies` | `_is_python_requirements_manifest_name` |
| `.dependency_versions` | `_normal_python` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `FactChange`, `RuleFacts`, `SourceFact` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots` |
| `.imports` | `build_module_path_resolver` |
| `.packages` | `discover_packages`, `stamp_inventory_packages` |
| `.python_stdlib` | `python_stdlib_module_names` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections` | `Counter`, `defaultdict`, `deque` |
| `collections.abc` | `Callable`, `Iterable`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `compact_text` |
| `llm_wiki_engine.knowledge_storage` | `KnowledgeStorageError`, `digest` |
| `llm_wiki_engine.knowledge_storage_io` | `read_guarded` |
| `llm_wiki_engine.source_selection` | `SourceSelectionError`, `locate_exact_repository_path` |
| `llm_wiki_engine.validation` | `nearest_path_scope`, `portable_path_key` |
| `pathlib` | `Path`, `PurePosixPath` |
| `re` | `re` |
| `tomllib` | `tomllib` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_dependencies.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_dependencies.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (14) |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Graph](../entities/drift_dependencies_Graph.md) | 139 | — | — |
| [_Manifest](../entities/drift_dependencies_Manifest.md) | 432 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_paths` | `(values: Iterable[str]) -> tuple[str, ...]` | — | — |
| `_artifact` | `(root: Path, path: str) -> bytes \| None` | — | — |
| `_request` | `(origin: str, scope: str, path: str \| None, *, applicable: bool = True) -> Collector` | — | — |
| `_boundary_owner` | `(path: str, boundaries: Mapping[str, str]) -> str \| None` | — | — |
| `_import_keys` | `(node: ast.Import \| ast.ImportFrom) -> Iterable[_Import]` | — | — |
| `_import_handler` | `(node: ast.ExceptHandler) -> bool` | — | — |
| `_lexical_imports` | `(content: bytes) -> tuple[Counter[_Import], dict[_Import, set[str]], bool]` | — | Recover statement guards and verify that the inventory retained their imports. |
| `_resolve_graph` | `(endpoint: DriftEndpoint, boundaries: Mapping[str, str], planned: Mapping[str, Collector], rule: str) -> tuple[_Graph, list[dict]]` | — | — |
| `_edge_changes` | `(base: _Graph, head: _Graph, boundaries: Mapping[str, str]) -> Iterable[FactChange]` | — | — |
| `_decimal` | `(value: str \| None) -> str` | — | — |
| `_normalize_specifier` | `(text: str) -> str` | — | — |
| `_marker` | `(text: str) -> list` | — | Parse a bounded marker subset without accepting Python expression syntax. |
| `_normalize_requirement` | `(text: str) -> tuple[str, str]` | — | — |
| `_project_manifest` | `(content: bytes, result: _Manifest) -> None` | — | — |
| `_requirements_source` | `(text: str) -> bool` | — | Distinguish source syntax from named distribution requirements. |
| `_requirements_manifest` | `(content: bytes, result: _Manifest) -> None` | — | — |
| `_manifest` | `(root: Path, path: str) -> _Manifest` | — | — |
| `_manifest_row` | `(result: _Manifest, other: _Manifest, request: Collector, rule: str) -> dict` | — | — |
| `_manifest_changes` | `(path: str, base: _Manifest, head: _Manifest) -> Iterable[FactChange]` | — | — |
| `_lock_file` | `(root: Path, path: str) -> tuple[SourceFact \| None, str \| None]` | — | — |
| `compare_dependencies` | `(snapshots: DriftSnapshots, *, boundaries: Mapping[str, str] \| None = None, manifests: Iterable[str] = (), lockfiles: Iterable[str] = (), rule: str = 'dependencies') -> RuleFacts` | — | Compare accepted static Python facts from both verified commits. |

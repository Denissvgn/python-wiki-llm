# python_imports Module

**Path:** `src/llm_wiki_cli/services/python_imports.py`

## Description

Python import roots and captured module bindings over selected inventory.

Separates module-root resolution from module namespace authority. Captured Python binding facts select matching imports for alias consumers, while dependency analysis retains all lexical imports. Inventories without binding capture retain their existing import-based compatibility fallback; that fallback does not establish live namespace correctness.

## Imports

| Source | Symbols |
|--------|---------|
| `.python_stdlib` | `python_stdlib_module_names` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `pathlib` | `Path`, `PurePosixPath` |
| `posixpath` | `posixpath` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/python_imports.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/python_imports.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (11) |
| Outbound | `src` (1) |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PythonImportScope](../entities/PythonImportScope.md) | 63 | — | — |
| [PythonModuleIndex](../entities/PythonModuleIndex.md) | 70 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `module_binding_imports` | `(file_data: Mapping) -> list[dict]` | — | Dependency imports imply module aliases only with matching binding facts. |
| `is_python_source` | `(filepath: str, data: object = None) -> bool` | — | — |
| `normalized_root` | `(value: object) -> str \| None` | — | — |
| `under_root` | `(path: str, root: str) -> bool` | — | — |
| `stamp_folder_roots` | `(inventory: Mapping[str, dict], source_paths: Iterable[str] = (), project_root: str \| Path \| None = None) -> None` | — | Record the folders that explain imports which no import root explains. |
| `_folders_above` | `(path: str) -> tuple[str, ...]` | — | — |
| `_relative_target` | `(module: str, importer: str) -> str \| None` | — | — |

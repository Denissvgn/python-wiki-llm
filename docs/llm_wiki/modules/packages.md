# packages Module

**Path:** `src/llm_wiki_cli/services/packages.py`

## Description

Discover Python packages within a source tree.

Walks the directory tree under *src_dir* looking for ``pyproject.toml``
and ``setup.py`` markers, then extracts package metadata (name, version,
source root).  Each discovered package is represented as a
:class:`PackageInfo` dataclass.

## Imports

| Source | Symbols |
|--------|---------|
| `.python_imports` | `normalized_root`, `stamp_folder_roots`, `under_root` |
| `.source_snapshot` | `SourceSnapshot` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `dataclasses` | `dataclass` |
| `llm_wiki_engine.path_policy` | `EXCLUDED_DIRS` |
| `llm_wiki_engine.validation` | `nearest_path_scope` |
| `pathlib` | `Path` |
| `posixpath` | `posixpath` |
| `tomli` | `tomllib` |
| `tomllib` | `tomllib` |
| `typing` | `TYPE_CHECKING`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_dependencies.py"]
    n1["src/llm_wiki_cli/services/extraction_service.py"]
    n2["src/llm_wiki_cli/services/imports.py"]
    n3["src/llm_wiki_cli/services/packages.py"]
    n4["src/llm_wiki_cli/services/python_imports.py"]
    n5["src/llm_wiki_cli/services/source_snapshot.py"]
    n6["src/llm_wiki_engine/path_policy.py"]
    n7["src/llm_wiki_engine/validation.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n7
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n5 --> n6
    n5 --> n7
    click n0 "../modules/drift_dependencies.md"
    click n1 "../modules/extraction_service.md"
    click n2 "../modules/imports.md"
    click n3 "../modules/packages.md"
    click n4 "../modules/python_imports.md"
    click n5 "../modules/source_snapshot.md"
    click n6 "../modules/path_policy.md"
    click n7 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_dependencies](../modules/drift_dependencies.md) |
| Inbound | [extraction_service](../modules/extraction_service.md) |
| Inbound | [imports](../modules/imports.md) |
| Outbound | [python_imports](../modules/python_imports.md) |
| Outbound | [source_snapshot](../modules/source_snapshot.md) |
| Outbound | [path_policy](../modules/path_policy.md) |
| Outbound | [validation](../modules/validation.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PackageInfo](../entities/PackageInfo.md) | 34 | — | Metadata for a single Python package discovered on disk. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_configured_import_roots` | `(text: str, *, setup_py: bool = False) -> tuple[str, ...] \| None` | — | Read literal packaging source roots without executing a build backend. |
| `_parse_pyproject_toml` | `(text: str) -> dict[str, str]` | — | Parse project metadata from PEP 621 first, then Poetry metadata. |
| `_parse_setup_py` | `(text: str) -> dict[str, str]` | — | Extract *name* and *version* from a ``setup.py`` via AST inspection. |
| `_package_marker_paths` | `(src_path: Path, source_snapshot: SourceSnapshot \| None) -> tuple[list[Path], list[Path]]` | — | — |
| `discover_packages` | `(src_dir: str, *, source_snapshot: SourceSnapshot \| None = None) -> list[PackageInfo]` | — | Return all Python packages found under *src_dir*. |
| `package_for_path` | `(filepath: str, packages: Sequence[PackageInfo]) -> PackageInfo \| None` | — | Return the nearest project owner without matching partial path prefixes. |
| `stamp_inventory_packages` | `(inventory: dict, packages: Sequence[PackageInfo], *, source_paths: Sequence[str] = (), project_root: str \| Path \| None = None) -> None` | — | Add a ``"package"`` key to each inventory entry in-place. |
| `_package_import_scope` | `(package: PackageInfo, source_paths: set[str]) -> dict` | — | — |

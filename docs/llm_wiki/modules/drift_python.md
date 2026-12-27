# drift_python Module

**Path:** `src/llm_wiki_cli/services/drift_python.py`

## Description

Compare accepted Python modules and explicitly selected static API declarations.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors.python_bindings` | `_scope_names`, `_walrus_names` |
| `..extractors.python_contracts` | `PARAM_VAR_KEYWORD`, `PARAM_VAR_POSITIONAL`, `_field_call`, `_unwrap_annotated`, `expression_to_str`, `extract_parameters`, `normalize_reference` |
| `..extractors.python_extractor` | `_extract_import_aliases` |
| `.drift_admission` | `Admission`, `PathOutcome` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `FactChange`, `RuleFacts`, `SourceFact` |
| `.drift_snapshots` | `DriftSnapshots`, `DriftSource` |
| `.source_snapshot` | `_sha256_bytes` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass` |
| `keyword` | `keyword` |
| `llm_wiki_engine.canonical_json` | `compact_text` |
| `llm_wiki_engine.validation` | `require_portable_relative_path` |
| `pathlib` | `Path`, `PurePosixPath` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_python.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_python.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (4) |
| Outbound | `src` (10) |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PythonExport](../entities/PythonExport.md) | 43 | — | One trusted public identity and the places to look for its declaration. |
| [_Namespace](../entities/Namespace.md) | 71 | — | — |
| [_Module](../entities/Module.md) | 109 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_export_path` | `(path: str) -> str` | — | — |
| `_records` | `(records: Iterable[dict], name: str, node: ast.stmt) -> list[dict]` | — | — |
| `_digest` | `(value: str) -> str` | — | — |
| `_type_value` | `(expression: str) -> str` | — | — |
| `_decorators` | `(node: ast.ClassDef \| ast.FunctionDef \| ast.AsyncFunctionDef) -> list[str]` | — | — |
| `_type_parameters` | `(node: ast.ClassDef \| ast.FunctionDef \| ast.AsyncFunctionDef) -> list[str]` | — | — |
| `_class_value` | `(node: ast.ClassDef, record: dict) -> dict` | — | — |
| `_signature` | `(node: ast.FunctionDef \| ast.AsyncFunctionDef, *, mode: str) -> dict` | — | — |
| `_field_type` | `(annotation: ast.expr, aliases: Mapping[str, str]) -> str` | — | — |
| `_field_value` | `(record: dict, node: ast.AnnAssign \| ast.Assign, aliases: Mapping[str, str]) -> tuple[dict \| None, str \| None]` | — | — |
| `_module_fact` | `(path: str) -> SourceFact` | — | — |
| `_moved_modules` | `(removed: list[str], added: list[str]) -> dict[str, str]` | — | Pair files with equal content, such as the empty initializers of packages. |
| `_module_changes` | `(sides: Mapping[str, DriftSource], departed: Mapping[str, set[str]]) -> tuple[list[FactChange], dict[str, dict[str, str]]]` | — | — |
| `_extract_symbol` | `(entry: PythonExport, paths: set[str], source: DriftSource, parsed: dict[str, _Module \| None]) -> tuple[SourceFact \| None, str \| None]` | — | — |
| `_exists_exact` | `(root: Path, relative: str, children: dict[Path, set[str]]) -> bool` | — | — |
| `compare_python` | `(snapshots: DriftSnapshots, *, public_api: Iterable[PythonExport] = (), rule: str = 'python-api') -> RuleFacts` | — | Collect selected module changes and allowlisted Python declaration changes. |

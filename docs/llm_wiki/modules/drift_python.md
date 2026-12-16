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
    n0["src/llm_wiki_cli/extractors/python_bindings.py"]
    n1["src/llm_wiki_cli/extractors/python_contracts.py"]
    n2["src/llm_wiki_cli/extractors/python_extractor.py"]
    n3["src/llm_wiki_cli/services/drift_admission.py"]
    n4["src/llm_wiki_cli/services/drift_evidence.py"]
    n5["src/llm_wiki_cli/services/drift_facts.py"]
    n6["src/llm_wiki_cli/services/drift_mapping.py"]
    n7["src/llm_wiki_cli/services/drift_python.py"]
    n8["src/llm_wiki_cli/services/drift_snapshots.py"]
    n9["src/llm_wiki_cli/services/source_snapshot.py"]
    n10["src/llm_wiki_engine/canonical_json.py"]
    n11["src/llm_wiki_engine/validation.py"]
    n2 --> n0
    n2 --> n1
    n3 --> n4
    n3 --> n9
    n3 --> n10
    n4 --> n10
    n5 --> n4
    n5 --> n11
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n7 --> n11
    n8 --> n3
    n8 --> n9
    n8 --> n10
    n8 --> n11
    n9 --> n11
    click n0 "../modules/python_bindings.md"
    click n1 "../modules/python_contracts.md"
    click n2 "../modules/python_extractor.md"
    click n3 "../modules/drift_admission.md"
    click n4 "../modules/drift_evidence.md"
    click n5 "../modules/drift_facts.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/drift_python.md"
    click n8 "../modules/drift_snapshots.md"
    click n9 "../modules/source_snapshot.md"
    click n10 "../modules/canonical_json.md"
    click n11 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_mapping](../modules/drift_mapping.md) |
| Outbound | [python_bindings](../modules/python_bindings.md) |
| Outbound | [python_contracts](../modules/python_contracts.md) |
| Outbound | [python_extractor](../modules/python_extractor.md) |
| Outbound | [drift_admission](../modules/drift_admission.md) |
| Outbound | [drift_evidence](../modules/drift_evidence.md) |
| Outbound | [drift_facts](../modules/drift_facts.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [source_snapshot](../modules/source_snapshot.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |
| Outbound | [validation](../modules/validation.md) |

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
| `_module_changes` | `(sides: Mapping[str, DriftSource], departed: Mapping[str, set[str]]) -> tuple[list[FactChange], dict[str, dict[str, str]]]` | — | — |
| `_extract_symbol` | `(entry: PythonExport, paths: set[str], source: DriftSource, parsed: dict[str, _Module \| None]) -> tuple[SourceFact \| None, str \| None]` | — | — |
| `_exists_exact` | `(root: Path, relative: str, children: dict[Path, set[str]]) -> bool` | — | — |
| `compare_python` | `(snapshots: DriftSnapshots, *, public_api: Iterable[PythonExport] = (), rule: str = 'python-api') -> RuleFacts` | — | Collect selected module changes and allowlisted Python declaration changes. |

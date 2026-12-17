# ComponentVisitor

**Location:** `src/llm_wiki_cli/extractors/python_extractor.py:1193`
**Kind:** Class
**Bases:** `ast.NodeVisitor`
**Module:** [python_extractor](../modules/python_extractor.md)

## Description

Collects Python declaration metadata and scoped import observations without executing the inspected module. Its import-only class walk preserves lexical order and enclosing function/type-only scope without duplicating methods, nested declarations, constants or module entry guards.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(deep: bool = False, module_globals: set[str] \| None = None, module_import_aliases: dict[str, str] \| None = None, data_effect_observations: list[dict] \| None = None, import_location_observations: list[dict] \| None = None, call_binding_facts: dict[int, dict] \| None = None, constructor_dispatch: dict[int, dict] \| None = None, observe_effect: Callable[[str, int, str, dict], None] \| None = None)` | — | — |
| `_import_scope` | `() -> str` | — | Classify where an import sits, or ``""`` when it runs at import time. |
| `_record_import` | `(record: dict, node: ast.Import \| ast.ImportFrom) -> None` | — | Retain the legacy import shape and optional source-location sidecar. |
| `visit_Import` | `(node)` | — | — |
| `visit_ImportFrom` | `(node)` | — | — |
| `visit_ClassDef` | `(node)` | — | — |
| `_visit_class_imports` | `(node: ast.ClassDef) -> None` | — | Collect only imports, retaining enclosing execution/type-only scopes. |
| `visit_FunctionDef` | `(node)` | — | — |
| `visit_AsyncFunctionDef` | `(node)` | — | — |
| `visit_Assign` | `(node)` | — | Detect module-level UPPER_CASE constants and ``__all__``. |
| `visit_AnnAssign` | `(node)` | — | Detect explicit PEP 613 module-level type aliases. |
| `visit_TypeAlias` | `(node)` | — | Detect PEP 695 aliases when the running Python parser supports them. |
| `visit_Module` | `(node)` | — | Seed the ``TYPE_CHECKING`` aliases before walking the module body. |
| `visit_If` | `(node)` | — | Detect the ``__main__`` entry guard and the ``TYPE_CHECKING`` guard. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ComponentVisitor (src/llm_wiki_cli/extractors/python_extractor.py)"]
    n1["ast.NodeVisitor"]
    n2["_scan_python_files (src/llm_wiki_cli/extractors/python_extractor.py)"]
    n3["_collect (src/llm_wiki_cli/services/drift_effects.py)"]
    n4["src/llm_wiki_cli/services/extraction_service.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/python_extractor.md"
    click n2 "../modules/python_extractor.md"
    click n3 "../modules/drift_effects.md"
    click n4 "../modules/extraction_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [python_extractor](../modules/python_extractor.md) | 14 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ast.NodeVisitor` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_scan_python_files` | call | [python_extractor](../modules/python_extractor.md) | 1 |
| `_collect` | call | [drift_effects](../modules/drift_effects.md) | 1 |
| `extraction_service` | import | [extraction_service](../modules/extraction_service.md) | — |

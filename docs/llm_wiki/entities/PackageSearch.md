# _PackageSearch

**Location:** `src/llm_wiki_cli/services/drift_history.py:265`
**Kind:** Class
**Bases:** `ast.NodeVisitor`
**Module:** [drift_history](../modules/drift_history.md)

## Description

Check import-time code, including direct calls into captured registration modules.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(side: _History, index: PythonModuleIndex, path: str, depth: int = 0)` | — | — |
| `generic_visit` | `(node: ast.AST) -> None` | — | — |
| `visit_Name` | `(node: ast.Name) -> None` | — | — |
| `visit_Attribute` | `(node: ast.Attribute) -> None` | — | — |
| `visit_Import` | `(node: ast.Import \| ast.ImportFrom) -> None` | — | — |
| `_module` | `(name: str, path: str) -> _PackageSearch` | — | — |
| `_check_export` | `(name: str) -> None` | — | — |
| `visit_ClassDef` | `(node: ast.ClassDef) -> None` | — | — |
| `visit_FunctionDef` | `(node: ast.FunctionDef) -> None` | — | — |
| `_body` | `(function: ast.FunctionDef) -> None` | — | — |
| `_call` | `(name: str) -> None` | — | — |
| `visit_Call` | `(node: ast.Call) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_PackageSearch (src/llm_wiki_cli/services/drift_history.py)"]
    n1["ast.NodeVisitor"]
    n2["_package_module (src/llm_wiki_cli/services/drift_history.py)"]
    n3["_PackageSearch._module (src/llm_wiki_cli/services/drift_history.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_history.md"
    click n2 "../modules/drift_history.md"
    click n3 "../modules/drift_history.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_history](../modules/drift_history.md) | 12 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ast.NodeVisitor` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_package_module` | call | [drift_history](../modules/drift_history.md) | 1 |
| `_PackageSearch._module` | call | [drift_history](../modules/drift_history.md) | 1 |
| `_PackageSearch._module` | type_reference | [drift_history](../modules/drift_history.md) | — |

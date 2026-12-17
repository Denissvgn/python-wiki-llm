# PythonModuleIndex

**Location:** `src/llm_wiki_cli/services/python_imports.py:70`
**Kind:** Class
**Bases:** —
**Module:** [python_imports](../modules/python_imports.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `PythonModuleIndex` in `src/llm_wiki_cli/services/python_imports.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `exact` | `dict[str, frozenset[str]]` | *required* | — |
| `scopes` | `tuple[PythonImportScope, ...]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `build` | `(inventory: Mapping) -> PythonModuleIndex` | `@classmethod` | — |
| `candidates` | `(module: str, importer: str) -> set[str]` | — | — |
| `_scope_candidates` | `(module: str, scope: PythonImportScope) -> set[str]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PythonModuleIndex (src/llm_wiki_cli/services/python_imports.py)"]
    n1["src/llm_wiki_cli/services/drift_callables.py"]
    n2["src/llm_wiki_cli/services/drift_dispatch.py"]
    n3["_PackageSearch.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n4["src/llm_wiki_cli/services/imports.py"]
    n5["src/llm_wiki_cli/services/module_coverage.py"]
    n6["PythonModuleIndex.build (src/llm_wiki_cli/services/python_imports.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/python_imports.md"
    click n1 "../modules/drift_callables.md"
    click n2 "../modules/drift_dispatch.md"
    click n3 "../modules/drift_history.md"
    click n4 "../modules/imports.md"
    click n5 "../modules/module_coverage.md"
    click n6 "../modules/python_imports.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [python_imports](../modules/python_imports.md) | 3 | `exact`, `scopes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_callables` | import | [drift_callables](../modules/drift_callables.md) | — |
| `drift_dispatch` | import | [drift_dispatch](../modules/drift_dispatch.md) | — |
| `_PackageSearch.__init__` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `imports` | import | [imports](../modules/imports.md) | — |
| `module_coverage` | import | [module_coverage](../modules/module_coverage.md) | — |
| `PythonModuleIndex.build` | call | [python_imports](../modules/python_imports.md) | 1 |
| `PythonModuleIndex.build` | type_reference | [python_imports](../modules/python_imports.md) | — |

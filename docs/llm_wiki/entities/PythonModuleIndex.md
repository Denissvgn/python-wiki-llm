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
| `folders` | `Mapping[str, tuple[str, ...]]` | `field(default_factory=dict)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `build` | `(inventory: Mapping) -> PythonModuleIndex` | `@classmethod` | — |
| `scope` | `(importer: str) -> PythonImportScope` | — | — |
| `candidates` | `(module: str, importer: str) -> set[str]` | — | — |
| `_matches` | `(module: str, roots: Iterable[str]) -> set[str]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PythonModuleIndex (src/llm_wiki_cli/services/python_imports.py)"]
    n1["_PackageSearch.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n2["src/llm_wiki_cli/services/imports.py"]
    n3["src/llm_wiki_cli/services/module_coverage.py"]
    n4["PythonModuleIndex.build (src/llm_wiki_cli/services/python_imports.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/python_imports.md"
    click n1 "../modules/drift_history.md"
    click n2 "../modules/imports.md"
    click n3 "../modules/module_coverage.md"
    click n4 "../modules/python_imports.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [python_imports](../modules/python_imports.md) | 4 | `exact`, `folders`, `scopes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_PackageSearch.__init__` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `imports` | import | [imports](../modules/imports.md) | — |
| `module_coverage` | import | [module_coverage](../modules/module_coverage.md) | — |
| `PythonModuleIndex.build` | call | [python_imports](../modules/python_imports.md) | 1 |
| `PythonModuleIndex.build` | type_reference | [python_imports](../modules/python_imports.md) | — |

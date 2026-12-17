# python_stdlib Module

**Path:** `src/llm_wiki_cli/services/python_stdlib.py`

## Description

Shared, interpreter-compatible Python standard-library module names.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/dependencies.py"]
    n1["src/llm_wiki_cli/services/drift_dependencies.py"]
    n2["src/llm_wiki_cli/services/drift_dependents.py"]
    n3["src/llm_wiki_cli/services/python_imports.py"]
    n4["src/llm_wiki_cli/services/python_stdlib.py"]
    n0 --> n3
    n0 --> n4
    n1 --> n0
    n1 --> n4
    n2 --> n1
    n2 --> n4
    n3 --> n4
    click n0 "../modules/services_dependencies.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_dependents.md"
    click n3 "../modules/python_imports.md"
    click n4 "../modules/python_stdlib.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [services_dependencies](../modules/services_dependencies.md) |
| Inbound | [drift_dependencies](../modules/drift_dependencies.md) |
| Inbound | [drift_dependents](../modules/drift_dependents.md) |
| Inbound | [python_imports](../modules/python_imports.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `python_stdlib_module_names` | `() -> frozenset[str]` | — | — |

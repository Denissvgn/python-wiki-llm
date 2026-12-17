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
    n1["src/llm_wiki_cli/services/drift_callables.py"]
    n2["src/llm_wiki_cli/services/drift_dependencies.py"]
    n3["src/llm_wiki_cli/services/drift_dependents.py"]
    n4["src/llm_wiki_cli/services/drift_dispatch.py"]
    n5["src/llm_wiki_cli/services/python_imports.py"]
    n6["src/llm_wiki_cli/services/python_stdlib.py"]
    n0 --> n5
    n0 --> n6
    n1 --> n5
    n1 --> n6
    n2 --> n0
    n2 --> n6
    n3 --> n2
    n3 --> n6
    n4 --> n5
    n4 --> n6
    n5 --> n6
    click n0 "../modules/services_dependencies.md"
    click n1 "../modules/drift_callables.md"
    click n2 "../modules/drift_dependencies.md"
    click n3 "../modules/drift_dependents.md"
    click n4 "../modules/drift_dispatch.md"
    click n5 "../modules/python_imports.md"
    click n6 "../modules/python_stdlib.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [services_dependencies](../modules/services_dependencies.md) |
| Inbound | [drift_callables](../modules/drift_callables.md) |
| Inbound | [drift_dependencies](../modules/drift_dependencies.md) |
| Inbound | [drift_dependents](../modules/drift_dependents.md) |
| Inbound | [drift_dispatch](../modules/drift_dispatch.md) |
| Inbound | [python_imports](../modules/python_imports.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `python_stdlib_module_names` | `() -> frozenset[str]` | — | — |

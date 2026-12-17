# _CallableModule

**Location:** `src/llm_wiki_cli/services/drift_callables.py:1015`
**Kind:** Class
**Bases:** —
**Module:** [drift_callables](../modules/drift_callables.md)

## Description

Resolve direct bindings only, using the original declaration and captured facts.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(path, tree, data, modules)` | — | — |
| `_namespace_calls` | `(tree, exposures)` | — | Only direct calls to a verified metadata-only visitor may see globals(). |
| `local` | `(node)` | — | — |
| `resolve` | `(expr, shadow = ()) -> str \| Owner` | — | Either a known standard-library symbol or one exact selected declaration. |
| `import_target` | `(name, member = '') -> str \| Owner` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_CallableModule (src/llm_wiki_cli/services/drift_callables.py)"]
    n1["build_callable_owners (src/llm_wiki_cli/services/drift_callables.py)"]
    n1 --> n0
    click n0 "../modules/drift_callables.md"
    click n1 "../modules/drift_callables.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_callables](../modules/drift_callables.md) | 5 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_callable_owners` | call | [drift_callables](../modules/drift_callables.md) | 1 |

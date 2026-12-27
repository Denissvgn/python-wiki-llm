# _History

**Location:** `src/llm_wiki_cli/services/drift_history.py:60`
**Kind:** Class
**Bases:** —
**Module:** [drift_history](../modules/drift_history.md)

## Description

One bounded read of retained Markdown, including non-registry documents.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(endpoint: DriftEndpoint, recorded: RecordedOwnership, wiki_dir: str, limits: LookupLimits, deadline: float)` | — | — |
| `check_time` | `() -> None` | — | — |
| `source` | `(path: str) -> bytes` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_History (src/llm_wiki_cli/services/drift_history.py)"]
    n1["_guarded_script (src/llm_wiki_cli/services/drift_history.py)"]
    n2["_open_removal (src/llm_wiki_cli/services/drift_history.py)"]
    n3["_package_module (src/llm_wiki_cli/services/drift_history.py)"]
    n4["_PackageSearch.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n5["_process_move (src/llm_wiki_cli/services/drift_history.py)"]
    n6["_setuptools_backend (src/llm_wiki_cli/services/drift_history.py)"]
    n7["_workflows (src/llm_wiki_cli/services/drift_history.py)"]
    n8["prove_history (src/llm_wiki_cli/services/drift_history.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/drift_history.md"
    click n1 "../modules/drift_history.md"
    click n2 "../modules/drift_history.md"
    click n3 "../modules/drift_history.md"
    click n4 "../modules/drift_history.md"
    click n5 "../modules/drift_history.md"
    click n6 "../modules/drift_history.md"
    click n7 "../modules/drift_history.md"
    click n8 "../modules/drift_history.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_history](../modules/drift_history.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_guarded_script` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_open_removal` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_package_module` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_PackageSearch.__init__` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_process_move` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_setuptools_backend` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_workflows` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `prove_history` | call | [drift_history](../modules/drift_history.md) | 2 |

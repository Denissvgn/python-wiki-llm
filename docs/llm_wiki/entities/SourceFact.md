# SourceFact

**Location:** `src/llm_wiki_cli/services/drift_facts.py:25`
**Kind:** Class
**Bases:** —
**Module:** [drift_facts](../modules/drift_facts.md)

**Decorators:** `@dataclass(frozen=True, order=True)`

## Description

A normalized value and its location on one side of the Git range.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `str` | *required* | — |
| `value` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SourceFact (src/llm_wiki_cli/services/drift_facts.py)"]
    n1["_edge_changes (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n2["_lock_file (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n3["_manifest_changes (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n4["_paths (src/llm_wiki_cli/services/drift_mapping.py)"]
    n5["src/llm_wiki_cli/services/drift_openapi.py"]
    n6["_extract_symbol (src/llm_wiki_cli/services/drift_python.py)"]
    n7["_module_fact (src/llm_wiki_cli/services/drift_python.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/drift_facts.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_dependencies.md"
    click n3 "../modules/drift_dependencies.md"
    click n4 "../modules/drift_mapping.md"
    click n5 "../modules/drift_openapi.md"
    click n6 "../modules/drift_python.md"
    click n7 "../modules/drift_python.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_facts](../modules/drift_facts.md) | 1 | `source`, `value` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_edge_changes` | call | [drift_dependencies](../modules/drift_dependencies.md) | 4 |
| `_lock_file` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `_lock_file` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_manifest_changes` | call | [drift_dependencies](../modules/drift_dependencies.md) | 2 |
| `_paths` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `drift_openapi` | import | [drift_openapi](../modules/drift_openapi.md) | — |
| `_extract_symbol` | call | [drift_python](../modules/drift_python.md) | 1 |
| `_extract_symbol` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_module_fact` | call | [drift_python](../modules/drift_python.md) | 1 |
| `_module_fact` | type_reference | [drift_python](../modules/drift_python.md) | — |

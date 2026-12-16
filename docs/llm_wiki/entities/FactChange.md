# FactChange

**Location:** `src/llm_wiki_cli/services/drift_facts.py:38`
**Kind:** Class
**Bases:** —
**Module:** [drift_facts](../modules/drift_facts.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Both locations survive moves. An absent side means proven absence.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `category` | `str` | *required* | — |
| `entity` | `str` | *required* | — |
| `before` | `SourceFact \| None` | *required* | — |
| `after` | `SourceFact \| None` | *required* | — |
| `review_only` | `bool` | `False` | — |
| `reason` | `str \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |
| `sort_key` | `() -> tuple` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FactChange (src/llm_wiki_cli/services/drift_facts.py)"]
    n1["_edge_changes (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n2["_manifest_changes (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n3["compare_dependencies (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n4["_paths (src/llm_wiki_cli/services/drift_mapping.py)"]
    n5["_changes (src/llm_wiki_cli/services/drift_openapi.py)"]
    n6["_module_changes (src/llm_wiki_cli/services/drift_python.py)"]
    n7["compare_python (src/llm_wiki_cli/services/drift_python.py)"]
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
| [drift_facts](../modules/drift_facts.md) | 2 | `after`, `before`, `category`, `entity`, `reason`, `review_only` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_edge_changes` | call | [drift_dependencies](../modules/drift_dependencies.md) | 3 |
| `_edge_changes` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_manifest_changes` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `_manifest_changes` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `compare_dependencies` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `_paths` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_changes` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `_module_changes` | call | [drift_python](../modules/drift_python.md) | 3 |
| `_module_changes` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `compare_python` | call | [drift_python](../modules/drift_python.md) | 1 |

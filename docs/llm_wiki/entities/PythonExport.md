# PythonExport

**Location:** `src/llm_wiki_cli/services/drift_python.py:43`
**Kind:** Class
**Bases:** —
**Module:** [drift_python](../modules/drift_python.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One trusted public identity and the places to look for its declaration.

``name`` is a top-level class or function, or a directly declared
``Class.member``. Paths are relative to the selected source root. An empty
path tuple searches all accepted Python files. Alternative paths let a
declaration retain its policy identity across a move.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `identity` | `str` | *required* | — |
| `name` | `str` | *required* | — |
| `paths` | `tuple[str, ...]` | `()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PythonExport (src/llm_wiki_cli/services/drift_python.py)"]
    n1["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n2["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n3["src/llm_wiki_cli/services/drift_ownership.py"]
    n4["_extract_symbol (src/llm_wiki_cli/services/drift_python.py)"]
    n5["compare_python (src/llm_wiki_cli/services/drift_python.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_python.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_mapping.md"
    click n3 "../modules/drift_ownership.md"
    click n4 "../modules/drift_python.md"
    click n5 "../modules/drift_python.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_python](../modules/drift_python.md) | 1 | `identity`, `name`, `paths` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `verify_generated_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `drift_ownership` | import | [drift_ownership](../modules/drift_ownership.md) | — |
| `_extract_symbol` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `compare_python` | type_reference | [drift_python](../modules/drift_python.md) | — |

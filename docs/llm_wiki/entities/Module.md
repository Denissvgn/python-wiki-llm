# _Module

**Location:** `src/llm_wiki_cli/services/drift_python.py:109`
**Kind:** Class
**Bases:** —
**Module:** [drift_python](../modules/drift_python.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Module` in `src/llm_wiki_cli/services/drift_python.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `namespace` | `_Namespace` | *required* | — |
| `inventory` | `dict` | *required* | — |
| `aliases` | `Mapping[str, str]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `capture` | `(source: DriftSource, path: str) -> _Module` | `@classmethod` | — |
| `declaration` | `(symbol: str) -> tuple[dict \| None, str \| None]` | — | — |
| `_member` | `(owner: ast.ClassDef, record: dict, member: str) -> tuple[dict \| None, str \| None]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Module (src/llm_wiki_cli/services/drift_python.py)"]
    n1["_extract_symbol (src/llm_wiki_cli/services/drift_python.py)"]
    n2["_Module.capture (src/llm_wiki_cli/services/drift_python.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_python.md"
    click n1 "../modules/drift_python.md"
    click n2 "../modules/drift_python.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_python](../modules/drift_python.md) | 3 | `aliases`, `inventory`, `namespace` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_extract_symbol` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `_Module.capture` | call | [drift_python](../modules/drift_python.md) | 1 |
| `_Module.capture` | type_reference | [drift_python](../modules/drift_python.md) | — |

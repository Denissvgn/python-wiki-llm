# _Namespace

**Location:** `src/llm_wiki_cli/services/drift_python.py:71`
**Kind:** Class
**Bases:** —
**Module:** [drift_python](../modules/drift_python.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Namespace` in `src/llm_wiki_cli/services/drift_python.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `direct` | `Mapping[str, list[ast.stmt]]` | *required* | — |
| `uncertain` | `set[str]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `capture` | `(body: list[ast.stmt], *, members: bool = False) -> _Namespace` | `@classmethod` | — |
| `locate` | `(name: str) -> tuple[ast.stmt \| None, str \| None]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Namespace (src/llm_wiki_cli/services/drift_python.py)"]
    n1["_Namespace.capture (src/llm_wiki_cli/services/drift_python.py)"]
    n1 --> n0
    click n0 "../modules/drift_python.md"
    click n1 "../modules/drift_python.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_python](../modules/drift_python.md) | 2 | `direct`, `uncertain` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Namespace.capture` | call | [drift_python](../modules/drift_python.md) | 1 |
| `_Namespace.capture` | type_reference | [drift_python](../modules/drift_python.md) | — |

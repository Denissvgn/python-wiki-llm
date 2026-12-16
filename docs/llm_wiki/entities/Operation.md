# _Operation

**Location:** `src/llm_wiki_cli/services/drift_openapi.py:71`
**Kind:** Class
**Bases:** —
**Module:** [drift_openapi](../modules/drift_openapi.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Operation` in `src/llm_wiki_cli/services/drift_openapi.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `parameters` | `_WireParameters \| None` | *required* | — |
| `body_required` | `bool \| None` | *required* | — |
| `body_unavailable` | `bool` | *required* | — |
| `nested` | `Mapping[str, list[str]] \| None` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Operation (src/llm_wiki_cli/services/drift_openapi.py)"]
    n1["_read_operations (src/llm_wiki_cli/services/drift_openapi.py)"]
    n2["_Spec.knows (src/llm_wiki_cli/services/drift_openapi.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_openapi.md"
    click n1 "../modules/drift_openapi.md"
    click n2 "../modules/drift_openapi.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_openapi](../modules/drift_openapi.md) | 0 | `body_required`, `body_unavailable`, `nested`, `parameters`, `path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_read_operations` | call | [drift_openapi](../modules/drift_openapi.md) | 1 |
| `_Spec.knows` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |

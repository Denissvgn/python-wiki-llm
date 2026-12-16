# _Spec

**Location:** `src/llm_wiki_cli/services/drift_openapi.py:80`
**Kind:** Class
**Bases:** —
**Module:** [drift_openapi](../modules/drift_openapi.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Spec` in `src/llm_wiki_cli/services/drift_openapi.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `operations` | `dict[_OperationKey, _Operation]` | `field(default_factory=dict)` | — |
| `unknown_routes` | `set[str]` | `field(default_factory=set)` | — |
| `unknown_operations` | `set[_OperationKey]` | `field(default_factory=set)` | — |
| `unknown_method_rosters` | `set[str]` | `field(default_factory=set)` | — |
| `gaps` | `set[str]` | `field(default_factory=set)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `knows` | `(key: _OperationKey) -> bool` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Spec (src/llm_wiki_cli/services/drift_openapi.py)"]
    n1["_changes (src/llm_wiki_cli/services/drift_openapi.py)"]
    n2["_observe (src/llm_wiki_cli/services/drift_openapi.py)"]
    n3["_qualify_path_fields (src/llm_wiki_cli/services/drift_openapi.py)"]
    n4["_read_operations (src/llm_wiki_cli/services/drift_openapi.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_openapi.md"
    click n1 "../modules/drift_openapi.md"
    click n2 "../modules/drift_openapi.md"
    click n3 "../modules/drift_openapi.md"
    click n4 "../modules/drift_openapi.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_openapi](../modules/drift_openapi.md) | 1 | `gaps`, `operations`, `unknown_method_rosters`, `unknown_operations`, `unknown_routes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_changes` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `_observe` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `_qualify_path_fields` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `_read_operations` | call | [drift_openapi](../modules/drift_openapi.md) | 1 |
| `_read_operations` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |

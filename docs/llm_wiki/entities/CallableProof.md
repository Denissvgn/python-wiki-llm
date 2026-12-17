# CallableProof

**Location:** `src/llm_wiki_cli/services/drift_callables.py:29`
**Kind:** Class
**Bases:** —
**Module:** [drift_callables](../modules/drift_callables.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `CallableProof` in `src/llm_wiki_cli/services/drift_callables.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `kind` | `str` | *required* | — |
| `line` | `int` | *required* | — |
| `delegates` | `tuple[Owner, ...]` | *required* | — |
| `effects` | `dict[str, list[dict]]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CallableProof (src/llm_wiki_cli/services/drift_callables.py)"]
    n1["_base (src/llm_wiki_cli/services/drift_callables.py)"]
    n2["_construct (src/llm_wiki_cli/services/drift_callables.py)"]
    n3["_guard (src/llm_wiki_cli/services/drift_callables.py)"]
    n4["build_callable_owners (src/llm_wiki_cli/services/drift_callables.py)"]
    n5["_delegates (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_callables.md"
    click n1 "../modules/drift_callables.md"
    click n2 "../modules/drift_callables.md"
    click n3 "../modules/drift_callables.md"
    click n4 "../modules/drift_callables.md"
    click n5 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_callables](../modules/drift_callables.md) | 0 | `delegates`, `effects`, `kind`, `line` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_base` | call | [drift_callables](../modules/drift_callables.md) | 1 |
| `_construct` | call | [drift_callables](../modules/drift_callables.md) | 2 |
| `_guard` | call | [drift_callables](../modules/drift_callables.md) | 1 |
| `build_callable_owners` | type_reference | [drift_callables](../modules/drift_callables.md) | — |
| `_delegates` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

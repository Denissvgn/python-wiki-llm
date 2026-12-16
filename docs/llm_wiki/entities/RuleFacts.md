# RuleFacts

**Location:** `src/llm_wiki_cli/services/drift_facts.py:63`
**Kind:** Class
**Bases:** —
**Module:** [drift_facts](../modules/drift_facts.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Keep the expected collector roster independent of the returned rows.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `rule` | `str` | *required* | — |
| `version` | `str` | *required* | — |
| `collectors` | `tuple[Collector, ...]` | *required* | — |
| `coverage` | `tuple[dict, ...]` | *required* | — |
| `changes` | `tuple[FactChange, ...]` | `()` | — |
| `limitations` | `tuple[str, ...]` | `()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |
| `definition` | `(*, required: bool) -> dict` | — | — |
| `complete` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RuleFacts (src/llm_wiki_cli/services/drift_facts.py)"]
    n1["compare_dependencies (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n2["compare_openapi (src/llm_wiki_cli/services/drift_openapi.py)"]
    n3["compare_python (src/llm_wiki_cli/services/drift_python.py)"]
    n4["discover_flow_impact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_facts.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_openapi.md"
    click n3 "../modules/drift_python.md"
    click n4 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_facts](../modules/drift_facts.md) | 3 | `changes`, `collectors`, `coverage`, `limitations`, `rule`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `compare_dependencies` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `compare_dependencies` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `compare_openapi` | call | [drift_openapi](../modules/drift_openapi.md) | 1 |
| `compare_openapi` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `compare_python` | call | [drift_python](../modules/drift_python.md) | 1 |
| `compare_python` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `discover_flow_impact` | call | [drift_reachability](../modules/drift_reachability.md) | 1 |

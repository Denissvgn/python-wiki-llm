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
    n1["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n2["compare_dependencies (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n3["_scope_evidence (src/llm_wiki_cli/services/drift_dependents.py)"]
    n4["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n5["_bindings (src/llm_wiki_cli/services/drift_mapping.py)"]
    n6["_identities (src/llm_wiki_cli/services/drift_mapping.py)"]
    n7["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n8["compare_openapi (src/llm_wiki_cli/services/drift_openapi.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/drift_facts.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_dependencies.md"
    click n3 "../modules/drift_dependents.md"
    click n4 "../modules/drift_dependents.md"
    click n5 "../modules/drift_mapping.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/drift_mapping.md"
    click n8 "../modules/drift_openapi.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_facts](../modules/drift_facts.md) | 3 | `changes`, `collectors`, `coverage`, `limitations`, `rule`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `compare_dependencies` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `compare_dependencies` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_scope_evidence` | call | [drift_dependents](../modules/drift_dependents.md) | 1 |
| `_scope_evidence` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |
| `discover_dependents` | call | [drift_dependents](../modules/drift_dependents.md) | 1 |
| `_bindings` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |
| `_bindings` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_identities` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `map_affected_sections` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |
| `compare_openapi` | call | [drift_openapi](../modules/drift_openapi.md) | 1 |
| `compare_openapi` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |

> References: showing 12 of 22 logical references; 10 omitted by the 12-row generated summary limit.

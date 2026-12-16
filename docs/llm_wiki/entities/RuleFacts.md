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
    n2["discover_dependents (src/llm_wiki_cli/services/drift_dependents.py)"]
    n3["_identities (src/llm_wiki_cli/services/drift_mapping.py)"]
    n4["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n5["compare_openapi (src/llm_wiki_cli/services/drift_openapi.py)"]
    n6["build_page_ownership (src/llm_wiki_cli/services/drift_owners.py)"]
    n7["compare_python (src/llm_wiki_cli/services/drift_python.py)"]
    n8["discover_flow_impact (src/llm_wiki_cli/services/drift_reachability.py)"]
    n9["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/drift_facts.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_dependents.md"
    click n3 "../modules/drift_mapping.md"
    click n4 "../modules/drift_mapping.md"
    click n5 "../modules/drift_openapi.md"
    click n6 "../modules/drift_owners.md"
    click n7 "../modules/drift_python.md"
    click n8 "../modules/drift_reachability.md"
    click n9 "../modules/drift_sections.md"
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
| `discover_dependents` | call | [drift_dependents](../modules/drift_dependents.md) | 1 |
| `_identities` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `map_affected_sections` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |
| `compare_openapi` | call | [drift_openapi](../modules/drift_openapi.md) | 1 |
| `compare_openapi` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `build_page_ownership` | call | [drift_owners](../modules/drift_owners.md) | 1 |
| `compare_python` | call | [drift_python](../modules/drift_python.md) | 1 |
| `compare_python` | type_reference | [drift_python](../modules/drift_python.md) | — |
| `discover_flow_impact` | call | [drift_reachability](../modules/drift_reachability.md) | 1 |
| `discover_sections` | call | [drift_sections](../modules/drift_sections.md) | 3 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.

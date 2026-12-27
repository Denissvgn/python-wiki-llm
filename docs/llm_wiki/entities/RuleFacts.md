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
    n1["_gap (src/llm_wiki_cli/services/drift_check.py)"]
    n2["_local_policy (src/llm_wiki_cli/services/drift_check.py)"]
    n3["_preview_inputs (src/llm_wiki_cli/services/drift_check.py)"]
    n4["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n5["language_coverage (src/llm_wiki_cli/services/drift_content.py)"]
    n6["compare_dependencies (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n7["_scope_evidence (src/llm_wiki_cli/services/drift_dependents.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/drift_facts.md"
    click n1 "../modules/drift_check.md"
    click n2 "../modules/drift_check.md"
    click n3 "../modules/drift_check.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_dependencies.md"
    click n7 "../modules/drift_dependents.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_facts](../modules/drift_facts.md) | 3 | `changes`, `collectors`, `coverage`, `limitations`, `rule`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_gap` | call | [drift_check](../modules/drift_check.md) | 1 |
| `_gap` | type_reference | [drift_check](../modules/drift_check.md) | — |
| `_local_policy` | call | [drift_check](../modules/drift_check.md) | 2 |
| `_local_policy` | type_reference | [drift_check](../modules/drift_check.md) | — |
| `_preview_inputs` | call | [drift_check](../modules/drift_check.md) | 1 |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `language_coverage` | call | [drift_content](../modules/drift_content.md) | 1 |
| `language_coverage` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `compare_dependencies` | call | [drift_dependencies](../modules/drift_dependencies.md) | 1 |
| `compare_dependencies` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_scope_evidence` | call | [drift_dependents](../modules/drift_dependents.md) | 1 |
| `_scope_evidence` | type_reference | [drift_dependents](../modules/drift_dependents.md) | — |

> References: showing 12 of 32 logical references; 20 omitted by the 12-row generated summary limit.

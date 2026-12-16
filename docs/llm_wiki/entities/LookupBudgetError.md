# LookupBudgetError

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:82`
**Kind:** Class
**Bases:** `KnowledgeStorageError`
**Module:** [drift_lookups](../modules/drift_lookups.md)

## Description

Keep actual spent work separate from rejected reservations.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(field: str, work: Mapping[str, int] \| None = None, fallback: str \| None = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LookupBudgetError (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["KnowledgeStorageError (src/llm_wiki_engine/knowledge_storage.py)"]
    n2["_budget (src/llm_wiki_cli/services/drift_lookups.py)"]
    n3["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n4["collect_drift_lookups (src/llm_wiki_cli/services/drift_lookups.py)"]
    n5["_check_budget (src/llm_wiki_cli/services/drift_sections.py)"]
    n6["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/knowledge_storage.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/drift_lookups.md"
    click n4 "../modules/drift_lookups.md"
    click n5 "../modules/drift_sections.md"
    click n6 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `KnowledgeStorageError` | [knowledge_storage](../modules/knowledge_storage.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_budget` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `_budget` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `capture_impact_lookup` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `collect_drift_lookups` | call | [drift_lookups](../modules/drift_lookups.md) | 2 |
| `_check_budget` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `discover_sections` | call | [drift_sections](../modules/drift_sections.md) | 2 |

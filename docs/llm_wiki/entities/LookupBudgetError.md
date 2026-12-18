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
    n5["SectionBudget._remaining (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n6["SectionBudget.account (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n7["SectionBudget.begin (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n8["SectionBudget.check_time (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n9["SectionBudget.recheck (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n10["_check_budget (src/llm_wiki_cli/services/drift_sections.py)"]
    n11["_load_owners (src/llm_wiki_cli/services/drift_sections.py)"]
    n12["_SectionRun.advance (src/llm_wiki_cli/services/drift_sections.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/knowledge_storage.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/drift_lookups.md"
    click n4 "../modules/drift_lookups.md"
    click n5 "../modules/drift_section_budget.md"
    click n6 "../modules/drift_section_budget.md"
    click n7 "../modules/drift_section_budget.md"
    click n8 "../modules/drift_section_budget.md"
    click n9 "../modules/drift_section_budget.md"
    click n10 "../modules/drift_sections.md"
    click n11 "../modules/drift_sections.md"
    click n12 "../modules/drift_sections.md"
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
| `SectionBudget._remaining` | call | [drift_section_budget](../modules/drift_section_budget.md) | 1 |
| `SectionBudget.account` | call | [drift_section_budget](../modules/drift_section_budget.md) | 1 |
| `SectionBudget.begin` | call | [drift_section_budget](../modules/drift_section_budget.md) | 3 |
| `SectionBudget.check_time` | call | [drift_section_budget](../modules/drift_section_budget.md) | 1 |
| `SectionBudget.recheck` | call | [drift_section_budget](../modules/drift_section_budget.md) | 4 |
| `_check_budget` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `_load_owners` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `_SectionRun.advance` | call | [drift_sections](../modules/drift_sections.md) | 2 |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.

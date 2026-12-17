# drift_section_budget Module

**Path:** `src/llm_wiki_cli/services/drift_section_budget.py`

## Description

One ledger across the owner roster, selected captures and final recheck.

## Imports

| Source | Symbols |
|--------|---------|
| `.drift_lookups` | `LookupBudgetError`, `LookupLimits` |
| `__future__` | `annotations` |
| `dataclasses` | `replace` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `pathlib` | `Path` |
| `time` | `time` |
| `typing` | `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_lookups.py"]
    n1["src/llm_wiki_cli/services/drift_section_budget.py"]
    n2["src/llm_wiki_cli/services/drift_sections.py"]
    n3["src/llm_wiki_engine/knowledge_storage_io.py"]
    n0 --> n3
    n1 --> n0
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_section_budget.md"
    click n2 "../modules/drift_sections.md"
    click n3 "../modules/knowledge_storage_io.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_sections](../modules/drift_sections.md) |
| Outbound | [drift_lookups](../modules/drift_lookups.md) |
| Outbound | [knowledge_storage_io](../modules/knowledge_storage_io.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SectionBudget](../entities/SectionBudget.md) | 15 | — | Reserve work before a partition and carry actual charges into the next. |

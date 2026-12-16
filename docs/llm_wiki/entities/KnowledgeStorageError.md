# KnowledgeStorageError

**Location:** `src/llm_wiki_engine/knowledge_storage.py:49`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [knowledge_storage](../modules/knowledge_storage.md)

## Description

A field-specific storage failure with a stable code for malformed data, incompatible formats, mutation or bounded-work exhaustion. Callers preserve these distinctions when reporting unavailable or invalid native input.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(field: str, message: str, *, code: str = 'storage-invalid')` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["KnowledgeStorageError (src/llm_wiki_engine/knowledge_storage.py)"]
    n1["ValueError"]
    n2["LookupBudgetError (src/llm_wiki_cli/services/drift_lookups.py)"]
    n3["src/llm_wiki_cli/api.py"]
    n4["src/llm_wiki_cli/commands/publication_candidate_cmd.py"]
    n5["src/llm_wiki_cli/commands/publication_cmd.py"]
    n6["src/llm_wiki_cli/commands/task_cmd.py"]
    n7["src/llm_wiki_cli/services/drift_content.py"]
    n8["src/llm_wiki_cli/services/drift_dependencies.py"]
    n9["src/llm_wiki_cli/services/drift_dependents.py"]
    n10["_Capture.batch (src/llm_wiki_cli/services/drift_lookups.py)"]
    n11["_Capture.finish (src/llm_wiki_cli/services/drift_lookups.py)"]
    n12["_Capture.full (src/llm_wiki_cli/services/drift_lookups.py)"]
    n13["_Capture.lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n14["_capture_impact (src/llm_wiki_cli/services/drift_lookups.py)"]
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
    n13 --> n0
    n14 --> n0
    click n0 "../modules/knowledge_storage.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/api.md"
    click n4 "../modules/publication_candidate_cmd.md"
    click n5 "../modules/publication_cmd.md"
    click n6 "../modules/task_cmd.md"
    click n7 "../modules/drift_content.md"
    click n8 "../modules/drift_dependencies.md"
    click n9 "../modules/drift_dependents.md"
    click n10 "../modules/drift_lookups.md"
    click n11 "../modules/drift_lookups.md"
    click n12 "../modules/drift_lookups.md"
    click n13 "../modules/drift_lookups.md"
    click n14 "../modules/drift_lookups.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [knowledge_storage](../modules/knowledge_storage.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |
| Subclass | `LookupBudgetError` | [drift_lookups](../modules/drift_lookups.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `api` | import | [api](../modules/api.md) | — |
| `publication_candidate_cmd` | import | [publication_candidate_cmd](../modules/publication_candidate_cmd.md) | — |
| `publication_cmd` | import | [publication_cmd](../modules/publication_cmd.md) | — |
| `task_cmd` | import | [task_cmd](../modules/task_cmd.md) | — |
| `drift_content` | import | [drift_content](../modules/drift_content.md) | — |
| `drift_dependencies` | import | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `drift_dependents` | import | [drift_dependents](../modules/drift_dependents.md) | — |
| `_Capture.batch` | call | [drift_lookups](../modules/drift_lookups.md) | 2 |
| `_Capture.finish` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `_Capture.full` | call | [drift_lookups](../modules/drift_lookups.md) | 4 |
| `_Capture.lookup` | call | [drift_lookups](../modules/drift_lookups.md) | 3 |
| `_capture_impact` | call | [drift_lookups](../modules/drift_lookups.md) | 2 |

> References: showing 12 of 126 logical references; 114 omitted by the 12-row generated summary limit.

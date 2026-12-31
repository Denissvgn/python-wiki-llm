# KnowledgeLoadResult

**Location:** `src/llm_wiki_engine/knowledge_loader.py:58`
**Kind:** Class
**Bases:** —
**Module:** [knowledge_loader](../modules/knowledge_loader.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Validated knowledge state or an explicit compatibility fallback.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `status` | `KnowledgeLoadState` | *required* | — |
| `surface` | `Mapping[str, Any] \| None` | *required* | — |
| `knowledge` | `KnowledgeIndex \| None` | *required* | — |
| `manifest_basis` | `SyncManifest \| None` | *required* | — |
| `issues` | `tuple[KnowledgeLoadIssue, ...]` | `()` | — |
| `underlying_status` | `KnowledgeLoadState \| None` | `None` | — |
| `rebuilt` | `bool` | `False` | — |
| `validated_artifacts` | `ValidatedKnowledgeArtifacts \| None` | `dataclass_field(default=None, repr=False, compare=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["KnowledgeLoadResult (src/llm_wiki_engine/knowledge_loader.py)"]
    n1["_build_context_knowledge_view (src/llm_wiki_cli/services/context_service.py)"]
    n2["_knowledge_error_view (src/llm_wiki_cli/services/context_service.py)"]
    n3["_full_records (src/llm_wiki_cli/services/drift_lookups.py)"]
    n4["_reliably_missing_source_paths (src/llm_wiki_cli/services/lint_service.py)"]
    n5["_assets (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n6["_capacity_warnings (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n7["_check_proposal (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n8["_required_snapshot (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n9["check_proposed_delivery (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n10["_validate_load_result (src/llm_wiki_engine/knowledge_consumption.py)"]
    n11["build_knowledge_read_view (src/llm_wiki_engine/knowledge_consumption.py)"]
    n12["load_knowledge_read_view (src/llm_wiki_engine/knowledge_consumption.py)"]
    n1 --> n0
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
    click n0 "../modules/knowledge_loader.md"
    click n1 "../modules/context_service.md"
    click n2 "../modules/context_service.md"
    click n3 "../modules/drift_lookups.md"
    click n4 "../modules/lint_service.md"
    click n5 "../modules/wiki_git_delivery.md"
    click n6 "../modules/wiki_git_delivery.md"
    click n7 "../modules/wiki_git_delivery.md"
    click n8 "../modules/wiki_git_delivery.md"
    click n9 "../modules/wiki_git_delivery.md"
    click n10 "../modules/knowledge_consumption.md"
    click n11 "../modules/knowledge_consumption.md"
    click n12 "../modules/knowledge_consumption.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [knowledge_loader](../modules/knowledge_loader.md) | 0 | `issues`, `knowledge`, `manifest_basis`, `rebuilt`, `status`, `surface`, `underlying_status`, `validated_artifacts` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_build_context_knowledge_view` | call | [context_service](../modules/context_service.md) | 1 |
| `_knowledge_error_view` | call | [context_service](../modules/context_service.md) | 2 |
| `_full_records` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `_reliably_missing_source_paths` | type_reference | [lint_service](../modules/lint_service.md) | — |
| `_assets` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `_capacity_warnings` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `_check_proposal` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `_required_snapshot` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `check_proposed_delivery` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `_validate_load_result` | type_reference | [knowledge_consumption](../modules/knowledge_consumption.md) | — |
| `build_knowledge_read_view` | type_reference | [knowledge_consumption](../modules/knowledge_consumption.md) | — |
| `load_knowledge_read_view` | call | [knowledge_consumption](../modules/knowledge_consumption.md) | 1 |

> References: showing 12 of 21 logical references; 9 omitted by the 12-row generated summary limit.

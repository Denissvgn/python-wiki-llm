# WorkflowDestination

**Location:** `src/llm_wiki_cli/services/workflow_migration.py:74`
**Kind:** Class
**Bases:** —
**Module:** [workflow_migration](../modules/workflow_migration.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

An allocated name is never enough to prove the previous file owner.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `name` | `str` | *required* | — |
| `source` | `str` | *required* | — |
| `symbol` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `legacy` | `() -> str` | `@property` | — |
| `header` | `() -> str` | `@property` | — |
| `path` | `() -> str` | `@property` | — |
| `allocates` | `(name: str) -> bool` | — | Whether this function can have had a page with this name. |
| `accepts` | `(name: str, source: str, text: str) -> bool` | — | Check committed source, generated identity and original allocation family. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkflowDestination (src/llm_wiki_cli/services/workflow_migration.py)"]
    n1["_workflows (src/llm_wiki_cli/services/drift_history.py)"]
    n2["_planned_workflow_moves (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["recorded_workflow (src/llm_wiki_cli/services/workflow_migration.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/workflow_migration.md"
    click n1 "../modules/drift_history.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/workflow_migration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [workflow_migration](../modules/workflow_migration.md) | 5 | `name`, `source`, `symbol` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_workflows` | call | [drift_history](../modules/drift_history.md) | 1 |
| `_planned_workflow_moves` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `recorded_workflow` | call | [workflow_migration](../modules/workflow_migration.md) | 1 |
| `recorded_workflow` | type_reference | [workflow_migration](../modules/workflow_migration.md) | — |

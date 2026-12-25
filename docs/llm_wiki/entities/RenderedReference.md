# RenderedReference

**Location:** `src/llm_wiki_cli/services/workflow_migration.py:106`
**Kind:** Class
**Bases:** —
**Module:** [workflow_migration](../modules/workflow_migration.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `RenderedReference` in `src/llm_wiki_cli/services/workflow_migration.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `syntax` | `str` | *required* | — |
| `target` | `str` | *required* | — |
| `context` | `str` | *required* | — |
| `section` | `str` | `''` | — |
| `line` | `str` | `''` | — |
| `raw_tag` | `str` | `''` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RenderedReference (src/llm_wiki_cli/services/workflow_migration.py)"]
    n1["rendered_workflow_references (src/llm_wiki_cli/services/workflow_migration.py)"]
    n1 --> n0
    click n0 "../modules/workflow_migration.md"
    click n1 "../modules/workflow_migration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [workflow_migration](../modules/workflow_migration.md) | 0 | `context`, `line`, `raw_tag`, `section`, `syntax`, `target` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `rendered_workflow_references` | call | [workflow_migration](../modules/workflow_migration.md) | 4 |
| `rendered_workflow_references` | type_reference | [workflow_migration](../modules/workflow_migration.md) | — |

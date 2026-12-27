# _Anchors

**Location:** `src/llm_wiki_cli/services/workflow_migration.py:115`
**Kind:** Class
**Bases:** `HTMLParser`
**Module:** [workflow_migration](../modules/workflow_migration.md)

## Description

Parse only raw HTML emitted by CommonMark, never the source document.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(source: str)` | — | — |
| `handle_starttag` | `(tag: str, attrs: list[tuple[str, str \| None]]) -> None` | — | — |
| `handle_endtag` | `(tag: str) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Anchors (src/llm_wiki_cli/services/workflow_migration.py)"]
    n1["HTMLParser"]
    n2["_inline_anchors (src/llm_wiki_cli/services/workflow_migration.py)"]
    n3["rendered_workflow_references (src/llm_wiki_cli/services/workflow_migration.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/workflow_migration.md"
    click n2 "../modules/workflow_migration.md"
    click n3 "../modules/workflow_migration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [workflow_migration](../modules/workflow_migration.md) | 3 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `HTMLParser` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_inline_anchors` | call | [workflow_migration](../modules/workflow_migration.md) | 1 |
| `rendered_workflow_references` | call | [workflow_migration](../modules/workflow_migration.md) | 1 |

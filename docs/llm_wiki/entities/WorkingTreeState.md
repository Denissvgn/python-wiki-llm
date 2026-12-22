# WorkingTreeState

**Location:** `src/llm_wiki_engine/knowledge_model.py:233`
**Kind:** Enum
**Bases:** `str`, `Enum`
**Module:** [knowledge_model](../modules/knowledge_model.md)

## Description

_Auto-generated from `WorkingTreeState` in `src/llm_wiki_engine/knowledge_model.py`._

## Attributes

| Name | Declared value | Description |
|------|-------|-------------|
| `UNKNOWN` | `'unknown'` | — |
| `CLEAN` | `'clean'` | — |
| `DIRTY` | `'dirty'` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkingTreeState (src/llm_wiki_engine/knowledge_model.py)"]
    n1["Enum"]
    n2["str"]
    n3["src/llm_wiki_cli/services/knowledge_orchestration.py"]
    n4["src/llm_wiki_cli/services/knowledge_projection.py"]
    n5["src/llm_wiki_cli/services/large_draft_preview.py"]
    n6["src/llm_wiki_cli/services/sync_runtime.py"]
    n7["_working_tree (src/llm_wiki_engine/knowledge_envelope.py)"]
    n0 --> n1
    n0 --> n2
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/knowledge_model.md"
    click n3 "../modules/knowledge_orchestration.md"
    click n4 "../modules/knowledge_projection.md"
    click n5 "../modules/large_draft_preview.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/knowledge_envelope.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [knowledge_model](../modules/knowledge_model.md) | 0 | `CLEAN`, `DIRTY`, `UNKNOWN` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Enum` | — |
| Base | `str` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `knowledge_orchestration` | import | [knowledge_orchestration](../modules/knowledge_orchestration.md) | — |
| `knowledge_projection` | import | [knowledge_projection](../modules/knowledge_projection.md) | — |
| `large_draft_preview` | import | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `sync_runtime` | import | [sync_runtime](../modules/sync_runtime.md) | — |
| `_working_tree` | call | [knowledge_envelope](../modules/knowledge_envelope.md) | 1 |
| `_working_tree` | type_reference | [knowledge_envelope](../modules/knowledge_envelope.md) | — |

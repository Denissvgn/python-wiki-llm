# ContextPacketUnavailableError

**Location:** `src/llm_wiki_cli/services/context_packet_builder.py:127`
**Kind:** Class
**Bases:** `ContextPacketError`
**Module:** [context_packet_builder](../modules/context_packet_builder.md)

## Description

A required read-only packet capability is unavailable.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str, *, field: str = 'context')` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContextPacketUnavailableError (src/llm_wiki_cli/services/context_packet_builder.py)"]
    n1["ContextPacketError (src/llm_wiki_engine/context_packet.py)"]
    n2["capture_budget_read (src/llm_wiki_cli/services/context_budget.py)"]
    n3["_fit_knowledge_packet_response (src/llm_wiki_cli/services/context_packet_builder.py)"]
    n4["_guard_windows_inputs (src/llm_wiki_cli/services/context_packet_builder.py)"]
    n5["_packet_basis (src/llm_wiki_cli/services/context_packet_builder.py)"]
    n6["_require_unbudgeted_reconciliation (src/llm_wiki_cli/services/context_packet_builder.py)"]
    n7["capture_context_read (src/llm_wiki_cli/services/context_packet_builder.py)"]
    n8["packet_from_captured_response (src/llm_wiki_cli/services/context_packet_builder.py)"]
    n9["_source_capture (src/llm_wiki_cli/services/task_context_v2.py)"]
    n10["build_scoped_task_read (src/llm_wiki_cli/services/task_context_v2.py)"]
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
    click n0 "../modules/context_packet_builder.md"
    click n1 "../modules/context_packet.md"
    click n2 "../modules/context_budget.md"
    click n3 "../modules/context_packet_builder.md"
    click n4 "../modules/context_packet_builder.md"
    click n5 "../modules/context_packet_builder.md"
    click n6 "../modules/context_packet_builder.md"
    click n7 "../modules/context_packet_builder.md"
    click n8 "../modules/context_packet_builder.md"
    click n9 "../modules/task_context_v2.md"
    click n10 "../modules/task_context_v2.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [context_packet_builder](../modules/context_packet_builder.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ContextPacketError` | [context_packet](../modules/context_packet.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `capture_budget_read` | call | [context_budget](../modules/context_budget.md) | 1 |
| `_fit_knowledge_packet_response` | call | [context_packet_builder](../modules/context_packet_builder.md) | 2 |
| `_guard_windows_inputs` | call | [context_packet_builder](../modules/context_packet_builder.md) | 2 |
| `_packet_basis` | call | [context_packet_builder](../modules/context_packet_builder.md) | 1 |
| `_require_unbudgeted_reconciliation` | call | [context_packet_builder](../modules/context_packet_builder.md) | 1 |
| `capture_context_read` | call | [context_packet_builder](../modules/context_packet_builder.md) | 4 |
| `packet_from_captured_response` | call | [context_packet_builder](../modules/context_packet_builder.md) | 1 |
| `_source_capture` | call | [task_context_v2](../modules/task_context_v2.md) | 1 |
| `build_scoped_task_read` | call | [task_context_v2](../modules/task_context_v2.md) | 3 |

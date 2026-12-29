# PageTransitionExecution

**Location:** `src/llm_wiki_engine/sync_transition_execution.py:154`
**Kind:** Class
**Bases:** —
**Module:** [sync_transition_execution](../modules/sync_transition_execution.md)

## Description

Keep rename originals until the surrounding generation/commit succeeds.

This is a bounded page-move recovery boundary, not a wiki transaction. On
failure partial generated output is retained alongside durable originals;
subsequent sync refuses to guess ownership from that partial state.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(wiki_dir: Path, plan: Any, *, preview: bool = False)` | — | — |
| `__enter__` | `()` | — | — |
| `__exit__` | `(exc_type, exc, traceback)` | — | — |
| `_repeated_slots` | `() -> list[tuple[str, str]]` | `@property` | — |
| `_journal` | `(state: str) -> None` | — | — |
| `_verified_recovery_manifest` | `()` | — | — |
| `_cleanup` | `() -> None` | — | — |
| `apply` | `(current_plan: Any) -> None` | — | — |
| `_note_spelling` | `(new: str) -> None` | — | Tell how to record a new name that Git misses, as the file system finds the old one as well. |
| `_expected` | `(relative: str) -> bytes \| None` | — | — |
| `read_text` | `(relative: str) -> str \| None` | — | — |
| `write` | `(relative: str, text: str) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageTransitionExecution (src/llm_wiki_engine/sync_transition_execution.py)"]
    n1["_apply_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n2["_apply_planned_diff (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_apply_sync_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_deprecate_existing_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_execute_prepared_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/sync_transition_execution.md"
    click n1 "../modules/sync_runtime.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_transition_execution](../modules/sync_transition_execution.md) | 12 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_apply_diff` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_planned_diff` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_apply_sync_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_deprecate_existing_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_execute_prepared_sync` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |

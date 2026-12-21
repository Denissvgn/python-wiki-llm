# _Destinations

**Location:** `src/llm_wiki_engine/maintenance_recovery.py:210`
**Kind:** Class
**Bases:** —
**Module:** [maintenance_recovery](../modules/maintenance_recovery.md)

## Description

Read-only preflight for guarded writes, with one walk per directory.

A missing leaf says nothing about whether its parents can be created.
Stop only at ENOENT. Check every existing component without following a
link, then check access where the first new entry would be created.
Publication still uses the guarded writer and its current-file checks.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `()` | — | — |
| `existing_parent` | `(path: Path) -> Path` | — | — |
| `check` | `(path: Path, *, replace = False, exclusive = False, lock = False) -> bool` | — | Return whether a safe file exists. Exclusive destinations must be absent. |
| `read` | `(path: Path, maximum: int, *, replace = False) -> bytes \| None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Destinations (src/llm_wiki_engine/maintenance_recovery.py)"]
    n1["_check_sidecar (src/llm_wiki_engine/maintenance_recovery.py)"]
    n2["_retain_recovery_catalogs (src/llm_wiki_engine/maintenance_recovery.py)"]
    n3["planned_recovery_bytes (src/llm_wiki_engine/maintenance_recovery.py)"]
    n4["check_sync_capacity (src/llm_wiki_engine/sync_recovery.py)"]
    n5["NewPageJournal._persist (src/llm_wiki_engine/sync_recovery.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/maintenance_recovery.md"
    click n1 "../modules/maintenance_recovery.md"
    click n2 "../modules/maintenance_recovery.md"
    click n3 "../modules/maintenance_recovery.md"
    click n4 "../modules/sync_recovery.md"
    click n5 "../modules/sync_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [maintenance_recovery](../modules/maintenance_recovery.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_sidecar` | type_reference | [maintenance_recovery](../modules/maintenance_recovery.md) | — |
| `_retain_recovery_catalogs` | call | [maintenance_recovery](../modules/maintenance_recovery.md) | 1 |
| `planned_recovery_bytes` | call | [maintenance_recovery](../modules/maintenance_recovery.md) | 1 |
| `check_sync_capacity` | call | [sync_recovery](../modules/sync_recovery.md) | 1 |
| `NewPageJournal._persist` | call | [sync_recovery](../modules/sync_recovery.md) | 1 |

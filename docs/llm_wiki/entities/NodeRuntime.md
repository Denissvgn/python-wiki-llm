# _NodeRuntime

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:392`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_NodeRuntime` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `executable` | `Path` | *required* | — |
| `stamp` | `tuple` | *required* | — |
| `digest` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `capture` | `(executable: Path) -> _NodeRuntime` | `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_NodeRuntime (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n2["_ExtractorHost.__init__ (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n3["_NodeRuntime.capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_snapshots.md"
    click n2 "../modules/drift_snapshots.md"
    click n3 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 1 | `digest`, `executable`, `stamp` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_capture` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `_ExtractorHost.__init__` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `_NodeRuntime.capture` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_NodeRuntime.capture` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |

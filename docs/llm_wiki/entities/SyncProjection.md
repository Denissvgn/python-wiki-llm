# SyncProjection

**Location:** `src/llm_wiki_cli/services/drift_projection.py:43`
**Kind:** Class
**Bases:** —
**Module:** [drift_projection](../modules/drift_projection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Keep actual preview decisions separate from independent expectations.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `expected` | `SourceProjection` | *required* | — |
| `staged` | `Mapping[str, str]` | *required* | — |
| `regenerated` | `frozenset[str]` | *required* | — |
| `retired_modules` | `frozenset[str]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncProjection (src/llm_wiki_cli/services/drift_projection.py)"]
    n1["_simulate_sync_dry_run (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1 --> n0
    click n0 "../modules/drift_projection.md"
    click n1 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_projection](../modules/drift_projection.md) | 0 | `expected`, `regenerated`, `retired_modules`, `staged` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_simulate_sync_dry_run` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |

# _PrivateHost

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:433`
**Kind:** Class
**Bases:** `NoProcessHost`
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

## Description

_Auto-generated from `_PrivateHost` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(work: Path, env: dict[str, str])` | — | — |
| `environ` | `() -> Mapping[str, str]` | `@property` | — |
| `cwd` | `() -> Path` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_PrivateHost (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["NoProcessHost (src/llm_wiki_engine/host.py)"]
    n2["_ExtractorHost (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n3["open_drift_snapshots (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n4["_dry_run (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n5["plan_sync_range (src/llm_wiki_cli/services/sync_range.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/host.md"
    click n2 "../modules/drift_snapshots.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/large_draft_preview.md"
    click n5 "../modules/sync_range.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 3 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NoProcessHost` | [host](../modules/host.md) |
| Subclass | `_ExtractorHost` | [drift_snapshots](../modules/drift_snapshots.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `open_drift_snapshots` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_dry_run` | call | [large_draft_preview](../modules/large_draft_preview.md) | 1 |
| `plan_sync_range` | call | [sync_range](../modules/sync_range.md) | 1 |

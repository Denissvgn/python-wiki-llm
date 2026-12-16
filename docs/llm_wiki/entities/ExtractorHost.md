# _ExtractorHost

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:406`
**Kind:** Class
**Bases:** `_PrivateHost`
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

## Description

Grant only the prepared extractors for the current source root.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(work, env, host, handles, source, tree, node_runtime: _NodeRuntime \| None)` | — | — |
| `run` | `(args, **options)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_ExtractorHost (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_PrivateHost (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n2["_inventory (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_snapshots.md"
    click n2 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_PrivateHost` | [drift_snapshots](../modules/drift_snapshots.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_inventory` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |

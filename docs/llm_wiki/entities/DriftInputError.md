# DriftInputError

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:59`
**Kind:** Class
**Bases:** `DriftSnapshotError`
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

## Description

A committed input that a person can correct.

A public report can show the text. It contains no diagnostic of another
program and no file content, only limits and names in the repository.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftInputError (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["DriftSnapshotError (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n2["src/llm_wiki_cli/services/drift_action.py"]
    n3["_accepted_tree (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n4["_capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n5["_endpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n6["_linked_ignores (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n7["_Objects.read (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n8["_Objects.tree (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n9["_private_links (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_snapshots.md"
    click n2 "../modules/drift_action.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/drift_snapshots.md"
    click n5 "../modules/drift_snapshots.md"
    click n6 "../modules/drift_snapshots.md"
    click n7 "../modules/drift_snapshots.md"
    click n8 "../modules/drift_snapshots.md"
    click n9 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `DriftSnapshotError` | [drift_snapshots](../modules/drift_snapshots.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_action` | import | [drift_action](../modules/drift_action.md) | — |
| `_accepted_tree` | call | [drift_snapshots](../modules/drift_snapshots.md) | 3 |
| `_capture` | call | [drift_snapshots](../modules/drift_snapshots.md) | 2 |
| `_endpoint` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_linked_ignores` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_Objects.read` | call | [drift_snapshots](../modules/drift_snapshots.md) | 2 |
| `_Objects.tree` | call | [drift_snapshots](../modules/drift_snapshots.md) | 5 |
| `_private_links` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |

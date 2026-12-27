# _Objects

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:142`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

## Description

Read raw typed objects, verifying the hash chain from commit to bytes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(repository: Path, work: Path, env: dict[str, str], sha: str, host, budget)` | — | — |
| `_git` | `(*args: str, data: bytes = b'') -> bytes` | — | — |
| `_batch` | `(option: str, ids: list[str]) -> bytes` | — | — |
| `unique_merge_base` | `(target: str, head: str) -> str \| None` | — | Check pinned IDs in the private Git directory without refs or grafts. |
| `queued` | `(target: str, base: str, head: str) -> bool` | — | Whether a merge queue could build base on the target and head on base. |
| `read` | `(kind: str, ids: list[str]) -> Iterator[bytes]` | — | — |
| `tree` | `(sha: str, *, executable: set[str] \| None = None, special: dict[str, tuple[str, str]] \| None = None) -> dict[str, str]` | — | Return regular files. Refuse links and submodules unless special collects them. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Objects (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_capture (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n2["_endpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n3["_private_links (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n4["read_commit_entries (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_snapshots.md"
    click n2 "../modules/drift_snapshots.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_capture` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |
| `_endpoint` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `_private_links` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |
| `read_commit_entries` | call | [drift_snapshots](../modules/drift_snapshots.md) | 1 |

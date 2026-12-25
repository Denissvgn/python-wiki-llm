# _Tree

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:421`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Tree` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `files` | `dict[str, str]` | *required* | — |
| `links` | `dict[str, str]` | `field(default_factory=dict)` | — |
| `special` | `dict[str, tuple[str, str]]` | `field(default_factory=dict)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `entries` | `() -> dict[str, str]` | `@property` | Every entry with an identity that also changes with its type. |
| `of_mode` | `(selected: str) -> Mapping[str, str]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Tree (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_endpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 2 | `files`, `links`, `special` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_endpoint` | call | [drift_snapshots](../modules/drift_snapshots.md) | 2 |
| `_endpoint` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |

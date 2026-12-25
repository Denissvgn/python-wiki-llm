# _Trees

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:333`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Trees` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `sha` | `str` | *required* | — |
| `root` | `Path` | *required* | — |
| `source_present` | `bool` | *required* | — |
| `accepted` | `SourceSnapshot` | *required* | — |
| `proposed` | `SourceSnapshot` | *required* | — |
| `changed_controls` | `tuple[str, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Trees (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_endpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1 --> n0
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_snapshots.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `accepted`, `changed_controls`, `proposed`, `root`, `sha`, `source_present` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_endpoint` | call | [drift_snapshots](../modules/drift_snapshots.md) | 2 |
| `_endpoint` | type_reference | [drift_snapshots](../modules/drift_snapshots.md) | — |

# OwnershipDecision

**Location:** `src/llm_wiki_cli/services/drift_ownership.py:116`
**Kind:** Class
**Bases:** —
**Module:** [drift_ownership](../modules/drift_ownership.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `OwnershipDecision` in `src/llm_wiki_cli/services/drift_ownership.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `report` | `dict` | *required* | — |
| `content` | `ContentVerification` | *required* | — |
| `verified_writer` | `bool` | *required* | — |
| `pending_refresh` | `bool` | *required* | — |
| `generated_paths` | `tuple[str, ...]` | *required* | — |
| `authored_paths` | `tuple[str, ...]` | *required* | — |
| `reviewed_topics` | `tuple[str, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnershipDecision (src/llm_wiki_cli/services/drift_ownership.py)"]
    n1["evaluate_ownership (src/llm_wiki_cli/services/drift_ownership.py)"]
    n1 --> n0
    click n0 "../modules/drift_ownership.md"
    click n1 "../modules/drift_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_ownership](../modules/drift_ownership.md) | 0 | `authored_paths`, `content`, `generated_paths`, `pending_refresh`, `report`, `reviewed_topics`, `verified_writer` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `evaluate_ownership` | call | [drift_ownership](../modules/drift_ownership.md) | 1 |
| `evaluate_ownership` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |

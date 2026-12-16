# CallSite

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:42`
**Kind:** Class
**Bases:** —
**Module:** [drift_reachability](../modules/drift_reachability.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Preserve even identical observations as separate occurrences.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `caller` | `Owner` | *required* | — |
| `target` | `Owner \| None` | *required* | — |
| `kind` | `str` | *required* | — |
| `line` | `int \| None` | *required* | — |
| `digest` | `str` | *required* | — |
| `occurrence` | `int` | *required* | — |
| `uncertain` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CallSite (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1["_sites (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 0 | `caller`, `digest`, `kind`, `line`, `occurrence`, `target`, `uncertain` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_sites` | call | [drift_reachability](../modules/drift_reachability.md) | 1 |
| `_sites` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

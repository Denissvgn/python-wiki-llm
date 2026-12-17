# CallSite

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:46`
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
| `expression` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CallSite (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1["_lost_python_imports (src/llm_wiki_cli/services/drift_reachability.py)"]
    n2["_sites (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_reachability.md"
    click n2 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 0 | `caller`, `digest`, `expression`, `kind`, `line`, `occurrence`, `target`, `uncertain` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_lost_python_imports` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |
| `_sites` | call | [drift_reachability](../modules/drift_reachability.md) | 1 |
| `_sites` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

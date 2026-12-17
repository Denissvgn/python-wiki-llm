# _PossibleAccess

**Location:** `src/llm_wiki_cli/services/drift_dispatch.py:715`
**Kind:** Class
**Bases:** —
**Module:** [drift_dispatch](../modules/drift_dispatch.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Only keep the facts needed after all selected aliases have been scanned.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `owner` | `Owner \| None` | *required* | — |
| `receiver` | `str` | *required* | — |
| `module` | `bool` | *required* | — |
| `member` | `str \| None` | *required* | — |
| `attrgetter` | `bool` | *required* | — |
| `subscript` | `tuple[str \| None, bool] \| None` | *required* | — |
| `arguments` | `tuple[str, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_PossibleAccess (src/llm_wiki_cli/services/drift_dispatch.py)"]
    n1["_scan_references (src/llm_wiki_cli/services/drift_dispatch.py)"]
    n1 --> n0
    click n0 "../modules/drift_dispatch.md"
    click n1 "../modules/drift_dispatch.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dispatch](../modules/drift_dispatch.md) | 0 | `arguments`, `attrgetter`, `member`, `module`, `owner`, `receiver`, `subscript` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_scan_references` | call | [drift_dispatch](../modules/drift_dispatch.md) | 3 |

# OwnedPage

**Location:** `src/llm_wiki_cli/services/drift_owners.py:39`
**Kind:** Class
**Bases:** —
**Module:** [drift_owners](../modules/drift_owners.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `OwnedPage` in `src/llm_wiki_cli/services/drift_owners.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `str` | *required* | — |
| `path` | `str` | *required* | — |
| `kind` | `PageKind` | *required* | — |
| `locator` | `str` | *required* | — |
| `sections` | `tuple[OwnedSection, ...]` | *required* | — |
| `symbol` | `str \| None` | `None` | — |
| `occurrence` | `int \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnedPage (src/llm_wiki_cli/services/drift_owners.py)"]
    n1["src/llm_wiki_cli/services/drift_mapping.py"]
    n2["_destinations (src/llm_wiki_cli/services/drift_owners.py)"]
    n3["_pages (src/llm_wiki_cli/services/drift_owners.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_owners.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_owners.md"
    click n3 "../modules/drift_owners.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_owners](../modules/drift_owners.md) | 0 | `kind`, `locator`, `occurrence`, `path`, `sections`, `source`, `symbol` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_destinations` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `_pages` | type_reference | [drift_owners](../modules/drift_owners.md) | — |

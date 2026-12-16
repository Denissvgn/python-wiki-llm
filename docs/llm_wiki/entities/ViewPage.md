# ViewPage

**Location:** `src/llm_wiki_cli/services/drift_views.py:30`
**Kind:** Class
**Bases:** —
**Module:** [drift_views](../modules/drift_views.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `ViewPage` in `src/llm_wiki_cli/services/drift_views.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `kind` | `PageKind` | *required* | — |
| `locator` | `str` | *required* | — |
| `sections` | `tuple[OwnedSection, ...]` | *required* | — |
| `source` | `str \| None` | `None` | — |
| `symbol` | `str \| None` | `None` | — |
| `category` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ViewPage (src/llm_wiki_cli/services/drift_views.py)"]
    n1["src/llm_wiki_cli/services/drift_mapping.py"]
    n2["_candidates (src/llm_wiki_cli/services/drift_views.py)"]
    n3["_existing (src/llm_wiki_cli/services/drift_views.py)"]
    n4["_matches_entry (src/llm_wiki_cli/services/drift_views.py)"]
    n5["_observe (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_views.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_views.md"
    click n3 "../modules/drift_views.md"
    click n4 "../modules/drift_views.md"
    click n5 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_views](../modules/drift_views.md) | 0 | `category`, `kind`, `locator`, `path`, `sections`, `source`, `symbol` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_candidates` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_existing` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_matches_entry` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_observe` | type_reference | [drift_views](../modules/drift_views.md) | — |

# OwnedSection

**Location:** `src/llm_wiki_cli/services/drift_owners.py:28`
**Kind:** Class
**Bases:** —
**Module:** [drift_owners](../modules/drift_owners.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `OwnedSection` in `src/llm_wiki_cli/services/drift_owners.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `locator` | `str` | *required* | — |
| `heading_path` | `tuple[str, ...]` | *required* | — |
| `ownership` | `SectionOwnership` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `title` | `() -> str` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnedSection (src/llm_wiki_cli/services/drift_owners.py)"]
    n1["PageTarget.matches (src/llm_wiki_cli/services/drift_mapping.py)"]
    n2["_sections (src/llm_wiki_cli/services/drift_owners.py)"]
    n3["_observe (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_owners.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_owners.md"
    click n3 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_owners](../modules/drift_owners.md) | 1 | `heading_path`, `locator`, `ownership` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PageTarget.matches` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_sections` | call | [drift_owners](../modules/drift_owners.md) | 1 |
| `_sections` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `_observe` | call | [drift_views](../modules/drift_views.md) | 1 |
| `_observe` | type_reference | [drift_views](../modules/drift_views.md) | — |

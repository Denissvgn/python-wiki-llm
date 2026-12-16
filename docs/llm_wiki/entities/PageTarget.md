# PageTarget

**Location:** `src/llm_wiki_cli/services/drift_mapping.py:39`
**Kind:** Class
**Bases:** —
**Module:** [drift_mapping](../modules/drift_mapping.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A missing projection or observation is meaningful only with its coverage.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `str` | *required* | — |
| `path` | `str` | *required* | — |
| `expected` | `OwnedPage \| None` | *required* | — |
| `observed` | `tuple[ObservedSection, ...]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `kind` | `() -> PageKind` | `@property` | — |
| `uid` | `() -> str \| None` | `@property` | — |
| `matches` | `() -> tuple[tuple[OwnedSection, ObservedSection \| None], ...]` | `@property` | Match exact coordinates. Retired and additional sections stay in observed. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageTarget (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1["_identities (src/llm_wiki_cli/services/drift_mapping.py)"]
    n2["_join (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_mapping.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_mapping.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_mapping](../modules/drift_mapping.md) | 3 | `expected`, `observed`, `path`, `source` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_identities` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_join` | call | [drift_mapping](../modules/drift_mapping.md) | 2 |
| `_join` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |

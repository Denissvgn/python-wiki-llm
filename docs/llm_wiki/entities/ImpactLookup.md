# ImpactLookup

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:135`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `ImpactLookup` in `src/llm_wiki_cli/services/drift_lookups.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `snapshot` | `LookupSnapshot` | *required* | — |
| `records` | `Mapping[str, Sequence[Row]]` | *required* | — |
| `knowledge` | `Row` | *required* | — |
| `fallback` | `str \| None` | *required* | — |
| `work` | `Mapping[str, int]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `page` | `(offset: int, limit: int) -> LookupPage` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ImpactLookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 1 | `fallback`, `knowledge`, `records`, `snapshot`, `work` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `capture_impact_lookup` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `capture_impact_lookup` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |

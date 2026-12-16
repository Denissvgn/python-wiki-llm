# LookupPage

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:117`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `LookupPage` in `src/llm_wiki_cli/services/drift_lookups.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `snapshot` | `LookupSnapshot` | *required* | — |
| `offset` | `int` | *required* | — |
| `totals` | `Mapping[str, int]` | *required* | — |
| `records` | `Mapping[str, Sequence[Row]]` | *required* | — |
| `next_offset` | `int \| None` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LookupPage (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["exhaust_lookup_pages (src/llm_wiki_cli/services/drift_lookups.py)"]
    n2["ImpactLookup.page (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
    click n2 "../modules/drift_lookups.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 0 | `next_offset`, `offset`, `records`, `snapshot`, `totals` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `exhaust_lookup_pages` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `ImpactLookup.page` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `ImpactLookup.page` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |

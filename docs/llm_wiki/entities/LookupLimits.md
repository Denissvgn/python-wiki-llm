# LookupLimits

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:93`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Maximum cumulative work for a lookup and its single possible fallback.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `bytes` | `int` | `_MAX_BYTES` | — |
| `expanded_bytes` | `int` | `_MAX_BYTES` | — |
| `records` | `int` | `_MAX_RECORDS` | — |
| `selectors` | `int` | `_MAX_SELECTORS` | — |
| `pages` | `int` | `_MAX_PAGES` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LookupLimits (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["_Capture.__init__ (src/llm_wiki_cli/services/drift_lookups.py)"]
    n2["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n3["collect_drift_lookups (src/llm_wiki_cli/services/drift_lookups.py)"]
    n4["exhaust_lookup_pages (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/drift_lookups.md"
    click n4 "../modules/drift_lookups.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 1 | `bytes`, `expanded_bytes`, `pages`, `records`, `selectors` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Capture.__init__` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `capture_impact_lookup` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `collect_drift_lookups` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `exhaust_lookup_pages` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |

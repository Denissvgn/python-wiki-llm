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
    n5["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n6["_join (src/llm_wiki_cli/services/drift_sections.py)"]
    n7["_owners (src/llm_wiki_cli/services/drift_sections.py)"]
    n8["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n9["read_recorded_ownership (src/llm_wiki_cli/services/drift_sections.py)"]
    n10["_observe (src/llm_wiki_cli/services/drift_views.py)"]
    n11["discover_views (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/drift_lookups.md"
    click n4 "../modules/drift_lookups.md"
    click n5 "../modules/drift_mapping.md"
    click n6 "../modules/drift_sections.md"
    click n7 "../modules/drift_sections.md"
    click n8 "../modules/drift_sections.md"
    click n9 "../modules/drift_sections.md"
    click n10 "../modules/drift_views.md"
    click n11 "../modules/drift_views.md"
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
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_join` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_owners` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `read_recorded_ownership` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_observe` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `discover_views` | type_reference | [drift_views](../modules/drift_views.md) | — |

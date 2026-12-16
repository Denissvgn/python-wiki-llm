# LookupLimits

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:108`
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
    n1["_committed_wiki (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n4["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n5["_Capture.__init__ (src/llm_wiki_cli/services/drift_lookups.py)"]
    n6["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n7["collect_drift_lookups (src/llm_wiki_cli/services/drift_lookups.py)"]
    n8["exhaust_lookup_pages (src/llm_wiki_cli/services/drift_lookups.py)"]
    n9["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n10["_join (src/llm_wiki_cli/services/drift_sections.py)"]
    n11["_owners (src/llm_wiki_cli/services/drift_sections.py)"]
    n12["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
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
    n12 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_lookups.md"
    click n6 "../modules/drift_lookups.md"
    click n7 "../modules/drift_lookups.md"
    click n8 "../modules/drift_lookups.md"
    click n9 "../modules/drift_mapping.md"
    click n10 "../modules/drift_sections.md"
    click n11 "../modules/drift_sections.md"
    click n12 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 1 | `bytes`, `expanded_bytes`, `pages`, `records`, `selectors` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_committed_wiki` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `verify_generated_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_Capture.__init__` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `capture_impact_lookup` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `collect_drift_lookups` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `exhaust_lookup_pages` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_join` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_owners` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.

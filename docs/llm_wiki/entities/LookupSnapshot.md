# LookupSnapshot

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:110`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `LookupSnapshot` in `src/llm_wiki_cli/services/drift_lookups.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `root_hash` | `str` | *required* | — |
| `manifest_hash` | `str` | *required* | — |
| `surface_hash` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LookupSnapshot (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n2["exhaust_lookup_pages (src/llm_wiki_cli/services/drift_lookups.py)"]
    n3["_owners (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 0 | `manifest_hash`, `root_hash`, `surface_hash` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `capture_impact_lookup` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `exhaust_lookup_pages` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `_owners` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `_owners` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

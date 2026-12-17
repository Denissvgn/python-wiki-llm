# LookupPartition

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:155`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A bounded selection inside one still-provisional section read.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `key` | `str` | *required* | — |
| `session` | `StorageReadSession` | *required* | — |
| `snapshot` | `LookupSnapshot` | *required* | — |
| `pages` | `Sequence[Row]` | *required* | — |
| `decoded_bytes` | `int` | *required* | — |
| `schema` | `str` | *required* | — |
| `manifest` | `SyncManifest` | *required* | — |
| `progress` | `dict[str, int]` | `field(default_factory=dict, compare=False, repr=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LookupPartition (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["_Capture.__init__ (src/llm_wiki_cli/services/drift_lookups.py)"]
    n2["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n3["collect_drift_lookups (src/llm_wiki_cli/services/drift_lookups.py)"]
    n4["_SectionRun.advance (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/drift_lookups.md"
    click n4 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 0 | `decoded_bytes`, `key`, `manifest`, `pages`, `progress`, `schema`, `session`, `snapshot` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Capture.__init__` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `capture_impact_lookup` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `collect_drift_lookups` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `_SectionRun.advance` | call | [drift_sections](../modules/drift_sections.md) | 1 |

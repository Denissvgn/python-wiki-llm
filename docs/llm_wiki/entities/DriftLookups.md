# DriftLookups

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:178`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DriftLookups` in `src/llm_wiki_cli/services/drift_lookups.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `snapshot` | `LookupSnapshot` | *required* | — |
| `records` | `Mapping[str, Sequence[Row]]` | *required* | — |
| `evidence` | `Row` | *required* | — |
| `work` | `Mapping[str, int]` | *required* | — |
| `fallback` | `str \| None` | *required* | — |
| `partition` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftLookups (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["collect_drift_lookups (src/llm_wiki_cli/services/drift_lookups.py)"]
    n2["_join (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
    click n2 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 0 | `evidence`, `fallback`, `partition`, `records`, `snapshot`, `work` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `collect_drift_lookups` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |
| `collect_drift_lookups` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `_join` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

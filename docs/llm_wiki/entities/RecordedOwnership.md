# RecordedOwnership

**Location:** `src/llm_wiki_cli/services/drift_sections.py:140`
**Kind:** Class
**Bases:** —
**Module:** [drift_sections](../modules/drift_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `RecordedOwnership` in `src/llm_wiki_cli/services/drift_sections.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `modules` | `frozenset[str]` | *required* | — |
| `sources` | `Mapping[str, str]` | *required* | — |
| `manifest_hash` | `str` | *required* | — |
| `flow_entries` | `Mapping[str, tuple[str, str, str]]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `source_at` | `(path: str) -> str \| None` | — | — |
| `occupants` | `(paths: Iterable[str]) -> set[str]` | — | Find the prior owners of proposed destinations, including tombstones. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RecordedOwnership (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["src/llm_wiki_cli/services/drift_mapping.py"]
    n2["read_recorded_ownership (src/llm_wiki_cli/services/drift_sections.py)"]
    n3["_matches_entry (src/llm_wiki_cli/services/drift_views.py)"]
    n4["_observe (src/llm_wiki_cli/services/drift_views.py)"]
    n5["discover_views (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_sections.md"
    click n3 "../modules/drift_views.md"
    click n4 "../modules/drift_views.md"
    click n5 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 2 | `flow_entries`, `manifest_hash`, `modules`, `sources` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `read_recorded_ownership` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `read_recorded_ownership` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_matches_entry` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_observe` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `discover_views` | type_reference | [drift_views](../modules/drift_views.md) | — |

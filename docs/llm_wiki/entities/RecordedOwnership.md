# RecordedOwnership

**Location:** `src/llm_wiki_cli/services/drift_sections.py:322`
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
| `_verified` | `_Owners \| None` | `field(default=None, compare=False, repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `flows` | `() -> Mapping[str, Row]` | `@property` | Committed surface rows by entry ID, including unbound observations. |
| `manifest` | `() -> SyncManifest \| None` | `@property` | Rendering must consume the same verified metadata as section discovery. |
| `managed` | `() -> Mapping[str, str]` | `@property` | Flow and workflow pages with their source. A sync never writes one without a source. |
| `source_at` | `(path: str) -> str \| None` | — | — |
| `occupants` | `(paths: Iterable[str]) -> set[str]` | — | Find the prior owners of proposed destinations, including tombstones. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RecordedOwnership (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["_History.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n2["prove_history (src/llm_wiki_cli/services/drift_history.py)"]
    n3["src/llm_wiki_cli/services/drift_mapping.py"]
    n4["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n5["read_recorded_ownership (src/llm_wiki_cli/services/drift_sections.py)"]
    n6["_matches_entry (src/llm_wiki_cli/services/drift_views.py)"]
    n7["_observe (src/llm_wiki_cli/services/drift_views.py)"]
    n8["discover_views (src/llm_wiki_cli/services/drift_views.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_history.md"
    click n2 "../modules/drift_history.md"
    click n3 "../modules/drift_mapping.md"
    click n4 "../modules/drift_sections.md"
    click n5 "../modules/drift_sections.md"
    click n6 "../modules/drift_views.md"
    click n7 "../modules/drift_views.md"
    click n8 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 5 | `_verified`, `flow_entries`, `manifest_hash`, `modules`, `sources` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_History.__init__` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `prove_history` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `read_recorded_ownership` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `read_recorded_ownership` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_matches_entry` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_observe` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `discover_views` | type_reference | [drift_views](../modules/drift_views.md) | — |

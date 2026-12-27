# _Owners

**Location:** `src/llm_wiki_cli/services/drift_sections.py:289`
**Kind:** Class
**Bases:** —
**Module:** [drift_sections](../modules/drift_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Owners` in `src/llm_wiki_cli/services/drift_sections.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `identity` | `str` | *required* | — |
| `snapshot` | `LookupSnapshot` | *required* | — |
| `manifest` | `SyncManifest` | *required* | — |
| `pages` | `Mapping[str, Row]` | *required* | — |
| `uids` | `Mapping[str, str]` | *required* | — |
| `names` | `Mapping[str, Set[str]]` | *required* | — |
| `flows` | `Mapping[str, Row]` | *required* | — |
| `entities` | `_RecordedEntityPages` | *required* | — |
| `budget` | `SectionBudget` | *required* | — |
| `schema` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Owners (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["_binding (src/llm_wiki_cli/services/drift_sections.py)"]
    n2["_join (src/llm_wiki_cli/services/drift_sections.py)"]
    n3["_load_owners (src/llm_wiki_cli/services/drift_sections.py)"]
    n4["_partition_ends (src/llm_wiki_cli/services/drift_sections.py)"]
    n5["_SectionRun.__init__ (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_sections.md"
    click n2 "../modules/drift_sections.md"
    click n3 "../modules/drift_sections.md"
    click n4 "../modules/drift_sections.md"
    click n5 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 0 | `budget`, `entities`, `flows`, `identity`, `manifest`, `names`, `pages`, `schema`, `snapshot`, `uids` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_binding` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_join` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_load_owners` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `_load_owners` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_partition_ends` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_SectionRun.__init__` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

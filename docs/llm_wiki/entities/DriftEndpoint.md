# DriftEndpoint

**Location:** `src/llm_wiki_cli/services/drift_snapshots.py:75`
**Kind:** Class
**Bases:** —
**Module:** [drift_snapshots](../modules/drift_snapshots.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DriftEndpoint` in `src/llm_wiki_cli/services/drift_snapshots.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `sha` | `str` | *required* | — |
| `root` | `Path` | *required* | — |
| `source_present` | `bool` | *required* | — |
| `accepted` | `DriftSource` | *required* | — |
| `proposed` | `DriftSource` | *required* | — |
| `changed_controls` | `tuple[str, ...]` | *required* | — |
| `specs` | `Mapping[str, PathOutcome]` | *required* | — |
| `profile` | `str` | *required* | — |
| `helpers` | `Mapping[str, str]` | *required* | — |
| `links` | `Mapping[str, str]` | `field(default_factory=dict)` | — |
| `submodules` | `Mapping[str, str]` | `field(default_factory=dict)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftEndpoint (src/llm_wiki_cli/services/drift_snapshots.py)"]
    n1["_committed_wiki (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["file_coverage (src/llm_wiki_cli/services/drift_content.py)"]
    n4["language_coverage (src/llm_wiki_cli/services/drift_content.py)"]
    n5["manifest_present (src/llm_wiki_cli/services/drift_content.py)"]
    n6["_resolve_graph (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n7["src/llm_wiki_cli/services/drift_dependents.py"]
    n8["build_effect_evidence (src/llm_wiki_cli/services/drift_effects.py)"]
    n9["_History.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n10["_selects_alike (src/llm_wiki_cli/services/drift_mapping.py)"]
    n11["_observe (src/llm_wiki_cli/services/drift_openapi.py)"]
    n12["_unread_sources (src/llm_wiki_cli/services/drift_owners.py)"]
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
    click n0 "../modules/drift_snapshots.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_dependencies.md"
    click n7 "../modules/drift_dependents.md"
    click n8 "../modules/drift_effects.md"
    click n9 "../modules/drift_history.md"
    click n10 "../modules/drift_mapping.md"
    click n11 "../modules/drift_openapi.md"
    click n12 "../modules/drift_owners.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_snapshots](../modules/drift_snapshots.md) | 0 | `accepted`, `changed_controls`, `helpers`, `links`, `profile`, `proposed`, `root`, `sha`, `source_present`, `specs`, `submodules` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_committed_wiki` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `file_coverage` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `language_coverage` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `manifest_present` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_resolve_graph` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `drift_dependents` | import | [drift_dependents](../modules/drift_dependents.md) | — |
| `build_effect_evidence` | type_reference | [drift_effects](../modules/drift_effects.md) | — |
| `_History.__init__` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_selects_alike` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_observe` | type_reference | [drift_openapi](../modules/drift_openapi.md) | — |
| `_unread_sources` | type_reference | [drift_owners](../modules/drift_owners.md) | — |

> References: showing 12 of 37 logical references; 25 omitted by the 12-row generated summary limit.

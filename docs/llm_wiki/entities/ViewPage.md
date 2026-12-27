# ViewPage

**Location:** `src/llm_wiki_cli/services/drift_views.py:29`
**Kind:** Class
**Bases:** —
**Module:** [drift_views](../modules/drift_views.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `ViewPage` in `src/llm_wiki_cli/services/drift_views.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `kind` | `PageKind` | *required* | — |
| `locator` | `str` | *required* | — |
| `sections` | `tuple[OwnedSection, ...]` | *required* | — |
| `source` | `str \| None` | `None` | — |
| `symbol` | `str \| None` | `None` | — |
| `category` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ViewPage (src/llm_wiki_cli/services/drift_views.py)"]
    n1["_difference (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_recorded_texts (src/llm_wiki_cli/services/drift_content.py)"]
    n4["_retired_content (src/llm_wiki_cli/services/drift_content.py)"]
    n5["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n6["src/llm_wiki_cli/services/drift_mapping.py"]
    n7["_infrastructure_page (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n8["_view_flow_pages (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n9["_candidates (src/llm_wiki_cli/services/drift_views.py)"]
    n10["_existing (src/llm_wiki_cli/services/drift_views.py)"]
    n11["_matches_entry (src/llm_wiki_cli/services/drift_views.py)"]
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
    click n0 "../modules/drift_views.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/drift_view_projection.md"
    click n8 "../modules/drift_view_projection.md"
    click n9 "../modules/drift_views.md"
    click n10 "../modules/drift_views.md"
    click n11 "../modules/drift_views.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_views](../modules/drift_views.md) | 0 | `category`, `kind`, `locator`, `path`, `sections`, `source`, `symbol` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_difference` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_recorded_texts` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_retired_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `verify_generated_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_infrastructure_page` | call | [drift_view_projection](../modules/drift_view_projection.md) | 1 |
| `_infrastructure_page` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |
| `_view_flow_pages` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |
| `_candidates` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_existing` | type_reference | [drift_views](../modules/drift_views.md) | — |
| `_matches_entry` | type_reference | [drift_views](../modules/drift_views.md) | — |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.

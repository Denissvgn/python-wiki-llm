# OwnedPage

**Location:** `src/llm_wiki_cli/services/drift_owners.py:40`
**Kind:** Class
**Bases:** —
**Module:** [drift_owners](../modules/drift_owners.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `OwnedPage` in `src/llm_wiki_cli/services/drift_owners.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `str` | *required* | — |
| `path` | `str` | *required* | — |
| `kind` | `PageKind` | *required* | — |
| `locator` | `str` | *required* | — |
| `sections` | `tuple[OwnedSection, ...]` | *required* | — |
| `symbol` | `str \| None` | `None` | — |
| `occurrence` | `int \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `rendered_as` | `(page: OwnedPage) -> bool` | — | Recognize this page in a rendering that includes the docstrings. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnedPage (src/llm_wiki_cli/services/drift_owners.py)"]
    n1["_difference (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_recorded_page (src/llm_wiki_cli/services/drift_content.py)"]
    n4["_recorded_texts (src/llm_wiki_cli/services/drift_content.py)"]
    n5["_retired_content (src/llm_wiki_cli/services/drift_content.py)"]
    n6["src/llm_wiki_cli/services/drift_mapping.py"]
    n7["_destinations (src/llm_wiki_cli/services/drift_owners.py)"]
    n8["_pages (src/llm_wiki_cli/services/drift_owners.py)"]
    n9["OwnedPage.rendered_as (src/llm_wiki_cli/services/drift_owners.py)"]
    n10["_render_sources (src/llm_wiki_cli/services/drift_projection.py)"]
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
    click n0 "../modules/drift_owners.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/drift_owners.md"
    click n8 "../modules/drift_owners.md"
    click n9 "../modules/drift_owners.md"
    click n10 "../modules/drift_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_owners](../modules/drift_owners.md) | 1 | `kind`, `locator`, `occurrence`, `path`, `sections`, `source`, `symbol` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_difference` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_recorded_page` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_recorded_page` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_recorded_texts` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_retired_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `_destinations` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `_pages` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `OwnedPage.rendered_as` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `_render_sources` | type_reference | [drift_projection](../modules/drift_projection.md) | — |

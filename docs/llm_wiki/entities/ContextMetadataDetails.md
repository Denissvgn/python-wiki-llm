# ContextMetadataDetails

**Location:** `src/llm_wiki_cli/api_types.py:17`
**Kind:** Class
**Bases:** `TypedDict`
**Module:** [api_types](../modules/api_types.md)

## Description

_Auto-generated from `ContextMetadataDetails` in `src/llm_wiki_cli/api_types.py`._

## Attributes

| Name | Type | Presence | Description |
|------|------|----------|-------------|
| `schema_version` | `Literal['llm-wiki-context-metadata-details/v1']` | *required* | — |
| `packet_id` | `str` | *required* | — |
| `source_snapshot` | `str` | *required* | — |
| `request_id` | `str` | *required* | — |
| `changes_digest` | `str` | *required* | — |
| `policy_digest` | `str` | *required* | — |
| `source_priorities` | `dict[str, Literal['high', 'medium', 'low']]` | *required* | — |
| `omitted_files` | `list[str]` | *required* | — |
| `details_digest` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContextMetadataDetails (src/llm_wiki_cli/api_types.py)"]
    n1["TypedDict"]
    n2["export_context_metadata (src/llm_wiki_cli/api.py)"]
    n3["export_context_metadata (src/llm_wiki_cli/services/context_metadata_export.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/api_types.md"
    click n2 "../modules/api.md"
    click n3 "../modules/context_metadata_export.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [api_types](../modules/api_types.md) | 0 | `changes_digest`, `details_digest`, `omitted_files`, `packet_id`, `policy_digest`, `request_id`, `schema_version`, `source_priorities`, `source_snapshot` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TypedDict` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `export_context_metadata` | type_reference | [api](../modules/api.md) | — |
| `export_context_metadata` | type_reference | [context_metadata_export](../modules/context_metadata_export.md) | — |

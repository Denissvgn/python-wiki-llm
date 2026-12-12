# WorkspaceStateError

**Location:** `src/llm_wiki_cli/api.py:395`
**Kind:** Class
**Bases:** `LlmWikiApiError`
**Module:** [api](../modules/api.md)

## Description

Raised when workspace state or an operational dependency is unusable.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkspaceStateError (src/llm_wiki_cli/api.py)"]
    n1["LlmWikiApiError (src/llm_wiki_cli/api.py)"]
    n2["_raise_api_error (src/llm_wiki_cli/api.py)"]
    n3["_raise_helper_preparation_api_error (src/llm_wiki_cli/api.py)"]
    n4["_raise_maintenance_api_error (src/llm_wiki_cli/api.py)"]
    n5["_raise_required_knowledge_api_error (src/llm_wiki_cli/api.py)"]
    n6["bootstrap_wiki (src/llm_wiki_cli/api.py)"]
    n7["build_context (src/llm_wiki_cli/api.py)"]
    n8["build_documentation_query_service (src/llm_wiki_cli/api.py)"]
    n9["export_context_metadata (src/llm_wiki_cli/api.py)"]
    n10["extract_source (src/llm_wiki_cli/api.py)"]
    n11["list_wiki_pages (src/llm_wiki_cli/api.py)"]
    n12["migrate_wiki (src/llm_wiki_cli/api.py)"]
    n13["sync_wiki (src/llm_wiki_cli/api.py)"]
    n0 --> n1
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
    n13 --> n0
    click n0 "../modules/api.md"
    click n1 "../modules/api.md"
    click n2 "../modules/api.md"
    click n3 "../modules/api.md"
    click n4 "../modules/api.md"
    click n5 "../modules/api.md"
    click n6 "../modules/api.md"
    click n7 "../modules/api.md"
    click n8 "../modules/api.md"
    click n9 "../modules/api.md"
    click n10 "../modules/api.md"
    click n11 "../modules/api.md"
    click n12 "../modules/api.md"
    click n13 "../modules/api.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [api](../modules/api.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `LlmWikiApiError` | [api](../modules/api.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_raise_api_error` | call | [api](../modules/api.md) | 5 |
| `_raise_helper_preparation_api_error` | call | [api](../modules/api.md) | 1 |
| `_raise_maintenance_api_error` | call | [api](../modules/api.md) | 1 |
| `_raise_required_knowledge_api_error` | call | [api](../modules/api.md) | 1 |
| `bootstrap_wiki` | call | [api](../modules/api.md) | 2 |
| `build_context` | call | [api](../modules/api.md) | 3 |
| `build_documentation_query_service` | call | [api](../modules/api.md) | 4 |
| `export_context_metadata` | call | [api](../modules/api.md) | 1 |
| `extract_source` | call | [api](../modules/api.md) | 2 |
| `list_wiki_pages` | call | [api](../modules/api.md) | 1 |
| `migrate_wiki` | call | [api](../modules/api.md) | 1 |
| `sync_wiki` | call | [api](../modules/api.md) | 1 |

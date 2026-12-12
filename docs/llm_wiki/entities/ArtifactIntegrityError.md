# ArtifactIntegrityError

**Location:** `src/llm_wiki_cli/api.py:399`
**Kind:** Class
**Bases:** `LlmWikiApiError`
**Module:** [api](../modules/api.md)

## Description

Raised when persisted or supplied artifact integrity cannot be trusted.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ArtifactIntegrityError (src/llm_wiki_cli/api.py)"]
    n1["LlmWikiApiError (src/llm_wiki_cli/api.py)"]
    n2["_raise_api_error (src/llm_wiki_cli/api.py)"]
    n3["_raise_maintenance_api_error (src/llm_wiki_cli/api.py)"]
    n4["export_context_metadata (src/llm_wiki_cli/api.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/api.md"
    click n1 "../modules/api.md"
    click n2 "../modules/api.md"
    click n3 "../modules/api.md"
    click n4 "../modules/api.md"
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
| `_raise_api_error` | call | [api](../modules/api.md) | 3 |
| `_raise_maintenance_api_error` | call | [api](../modules/api.md) | 1 |
| `export_context_metadata` | call | [api](../modules/api.md) | 1 |

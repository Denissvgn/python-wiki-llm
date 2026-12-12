# ContextMetadataDriftError

**Location:** `src/llm_wiki_cli/services/context_metadata_export.py:36`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [context_metadata_export](../modules/context_metadata_export.md)

## Description

The live capture differs from the packet's committed basis.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContextMetadataDriftError (src/llm_wiki_cli/services/context_metadata_export.py)"]
    n1["ValueError"]
    n2["src/llm_wiki_cli/api.py"]
    n3["export_context_metadata (src/llm_wiki_cli/services/context_metadata_export.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/context_metadata_export.md"
    click n2 "../modules/api.md"
    click n3 "../modules/context_metadata_export.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [context_metadata_export](../modules/context_metadata_export.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `api` | import | [api](../modules/api.md) | — |
| `export_context_metadata` | call | [context_metadata_export](../modules/context_metadata_export.md) | 1 |

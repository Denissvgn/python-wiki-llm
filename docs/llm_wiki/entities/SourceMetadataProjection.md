# SourceMetadataProjection

**Location:** `src/llm_wiki_engine/source_metadata.py:161`
**Kind:** Class
**Bases:** —
**Module:** [source_metadata](../modules/source_metadata.md)

## Description

Copy, validate and hash the full filtered classification once per capture.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(source_priorities: Mapping[str, str], basis: Mapping[str, Any])` | — | — |
| `project` | `(files: Mapping[str, Any], knowledge: Mapping[str, Any]) -> dict[str, Any]` | — | Project one candidate before rendering or counting its envelope. |
| `_omitted` | `(files: Mapping[str, Any]) -> list[str]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SourceMetadataProjection (src/llm_wiki_engine/source_metadata.py)"]
    n1["fit_payload (src/llm_wiki_cli/services/context_budget.py)"]
    n2["recover_source_metadata (src/llm_wiki_engine/source_metadata.py)"]
    n3["validate_source_metadata (src/llm_wiki_engine/source_metadata.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/source_metadata.md"
    click n1 "../modules/context_budget.md"
    click n2 "../modules/source_metadata.md"
    click n3 "../modules/source_metadata.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [source_metadata](../modules/source_metadata.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `fit_payload` | call | [context_budget](../modules/context_budget.md) | 1 |
| `recover_source_metadata` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `validate_source_metadata` | call | [source_metadata](../modules/source_metadata.md) | 1 |

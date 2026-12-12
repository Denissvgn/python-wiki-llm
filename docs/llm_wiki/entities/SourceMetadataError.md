# SourceMetadataError

**Location:** `src/llm_wiki_engine/source_metadata.py:35`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [source_metadata](../modules/source_metadata.md)

## Description

Invalid source projection, classification or detail commitment.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(field: str, message: str)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SourceMetadataError (src/llm_wiki_engine/source_metadata.py)"]
    n1["ValueError"]
    n2["src/llm_wiki_cli/api.py"]
    n3["src/llm_wiki_engine/context_packet.py"]
    n4["_check_size (src/llm_wiki_engine/source_metadata.py)"]
    n5["_count (src/llm_wiki_engine/source_metadata.py)"]
    n6["_digest (src/llm_wiki_engine/source_metadata.py)"]
    n7["_histogram (src/llm_wiki_engine/source_metadata.py)"]
    n8["_mapping (src/llm_wiki_engine/source_metadata.py)"]
    n9["_record (src/llm_wiki_engine/source_metadata.py)"]
    n10["_source_path (src/llm_wiki_engine/source_metadata.py)"]
    n11["_tier (src/llm_wiki_engine/source_metadata.py)"]
    n12["_validate_bounds (src/llm_wiki_engine/source_metadata.py)"]
    n13["_validate_paths (src/llm_wiki_engine/source_metadata.py)"]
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
    click n0 "../modules/source_metadata.md"
    click n2 "../modules/api.md"
    click n3 "../modules/context_packet.md"
    click n4 "../modules/source_metadata.md"
    click n5 "../modules/source_metadata.md"
    click n6 "../modules/source_metadata.md"
    click n7 "../modules/source_metadata.md"
    click n8 "../modules/source_metadata.md"
    click n9 "../modules/source_metadata.md"
    click n10 "../modules/source_metadata.md"
    click n11 "../modules/source_metadata.md"
    click n12 "../modules/source_metadata.md"
    click n13 "../modules/source_metadata.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [source_metadata](../modules/source_metadata.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `api` | import | [api](../modules/api.md) | — |
| `context_packet` | import | [context_packet](../modules/context_packet.md) | — |
| `_check_size` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_count` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_digest` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_histogram` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_mapping` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_record` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_source_path` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_tier` | call | [source_metadata](../modules/source_metadata.md) | 1 |
| `_validate_bounds` | call | [source_metadata](../modules/source_metadata.md) | 3 |
| `_validate_paths` | call | [source_metadata](../modules/source_metadata.md) | 2 |

> References: showing 12 of 19 logical references; 7 omitted by the 12-row generated summary limit.

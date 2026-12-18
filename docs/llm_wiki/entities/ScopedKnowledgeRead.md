# ScopedKnowledgeRead

**Location:** `src/llm_wiki_engine/knowledge_storage_access.py:35`
**Kind:** Class
**Bases:** —
**Module:** [knowledge_storage_access](../modules/knowledge_storage_access.md)

**Decorators:** `@dataclass`

## Description

Owns a selected logical slice, its validated manifest header, consumed Markdown and guarded read observations. Calling `finish` rechecks the consumed files and ranges before publication. It does not issue a full-artifact validation token.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `slice` | `KnowledgeSlice` | *required* | — |
| `manifest` | `ValidatedManifestHeader` | *required* | — |
| `markdown` | `dict[str, str]` | *required* | — |
| `reader` | `KnowledgeStoreReader` | `field(repr=False)` | — |
| `session` | `StorageReadSession` | `field(repr=False)` | — |
| `maintenance_validation` | `dict[str, Any] \| None` | `field(default=None)` | — |
| `maintenance_marker_present` | `bool` | `field(default=False, repr=False)` | — |
| `_implementation_inputs` | `tuple[dict, dict] \| None` | `field(default=None, repr=False)` | — |
| `_metered_payload` | `dict[str, Any] \| None` | `field(default=None, repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `finish` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ScopedKnowledgeRead (src/llm_wiki_engine/knowledge_storage_access.py)"]
    n1["_storage_receipt (src/llm_wiki_cli/services/task_context_v2.py)"]
    n2["_capture_slice (src/llm_wiki_engine/knowledge_storage_access.py)"]
    n3["capture_knowledge_slice (src/llm_wiki_engine/knowledge_storage_access.py)"]
    n4["src/llm_wiki_engine/search_discovery_capture.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/knowledge_storage_access.md"
    click n1 "../modules/task_context_v2.md"
    click n2 "../modules/knowledge_storage_access.md"
    click n3 "../modules/knowledge_storage_access.md"
    click n4 "../modules/search_discovery_capture.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [knowledge_storage_access](../modules/knowledge_storage_access.md) | 1 | `_implementation_inputs`, `_metered_payload`, `maintenance_marker_present`, `maintenance_validation`, `manifest`, `markdown`, `reader`, `session`, `slice` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_storage_receipt` | type_reference | [task_context_v2](../modules/task_context_v2.md) | — |
| `_capture_slice` | call | [knowledge_storage_access](../modules/knowledge_storage_access.md) | 1 |
| `capture_knowledge_slice` | type_reference | [knowledge_storage_access](../modules/knowledge_storage_access.md) | — |
| `search_discovery_capture` | import | [search_discovery_capture](../modules/search_discovery_capture.md) | — |

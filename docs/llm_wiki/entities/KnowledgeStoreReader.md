# KnowledgeStoreReader

**Location:** `src/llm_wiki_engine/knowledge_storage.py:509`
**Kind:** Class
**Bases:** —
**Module:** [knowledge_storage](../modules/knowledge_storage.md)

## Description

Traverses hash-bound catalogs and expands only the records needed by a selected read. It enforces encoded and expanded-data limits, validates routing ownership and preserves evidence multiplicity. Full materialization additionally audits the complete logical model and secondary indexes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root_bytes: bytes, read_object: Callable[[str, int], bytes], *, max_bytes: int = MAX_EXPANDED_BYTES, max_objects: int = MAX_READ_OBJECTS, max_expanded_bytes: int = MAX_EXPANDED_BYTES, max_slice_expanded_bytes: int = MAX_EXPANDED_BYTES, max_selected_records: int \| None = None)` | — | — |
| `_check_budget` | `() -> None` | — | — |
| `next_selection` | `(*, max_bytes: int, max_records: int, max_expanded_bytes: int, max_slice_expanded_bytes: int) -> None` | — | Use the same nodes and cumulative charges but check each slice's own aliases. |
| `selected_record_count` | `() -> int` | `@property` | Include records validated as dependencies of the selected output. |
| `_admit_selected_record` | `(collection: str, owner: str, record_id: str) -> None` | — | — |
| `statistics` | `() -> dict[str, Any]` | — | Statistics from the captured wire nodes; no second parse or audit. |
| `release_capture` | `() -> None` | — | Release decoder intermediates after their owner has retained physical bytes. |
| `_node` | `(desc: dict[str, Any], collection: str, prefix: str) -> dict[str, Any]` | — | — |
| `records` | `(collection: str, *, owner: str \| None = None, record_id: str \| None = None) -> Iterable[dict[str, Any]]` | — | — |
| `record` | `(collection: str, owner: str, record_id: str) -> dict[str, Any]` | — | — |
| `_charge_expanded` | `(amount: int) -> None` | — | — |
| `_expand` | `(value: Any, *, stack: tuple[str, ...] = (), depth: int = 0) -> Any` | — | — |
| `expand_record` | `(row: dict[str, Any]) -> Any` | — | — |
| `materialize` | `(*, audit_routes: bool = True) -> dict[str, Any]` | — | — |
| `_audit_lookup` | `(payload: dict[str, Any]) -> None` | — | — |
| `_lookup_references` | `(selector: str, *, collections = None) -> Iterable[dict[str, str]]` | — | — |
| `_concept_owner` | `(locator: str) -> str` | — | — |
| `_record_aliases` | `(collection: str, row: dict[str, Any], value: Any) -> set[str]` | — | — |
| `select` | `(selectors: Iterable[str], *, max_records: int = 1000, collections: Iterable[str] \| None = None, selector_collections: Mapping[str, str] \| None = None) -> KnowledgeSlice` | — | — |
| `_select_payload` | `(selectors: Iterable[str], *, max_records: int, collections: Iterable[str] \| None, selector_collections: Mapping[str, str] \| None = None) -> dict[str, Any]` | — | Internal reader-owned values. Detach once, after storage-specific validation. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["KnowledgeStoreReader (src/llm_wiki_engine/knowledge_storage.py)"]
    n1["PackedKnowledgeStoreReader (src/llm_wiki_engine/knowledge_packs.py)"]
    n2["_Capture.charge_metadata (src/llm_wiki_cli/services/drift_lookups.py)"]
    n3["open_knowledge_store (src/llm_wiki_engine/knowledge_packs.py)"]
    n4["physical_objects (src/llm_wiki_engine/knowledge_packs.py)"]
    n5["src/llm_wiki_engine/knowledge_storage_access.py"]
    n6["_prune_storage (src/llm_wiki_engine/knowledge_storage_lifecycle.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/knowledge_storage.md"
    click n1 "../modules/knowledge_packs.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/knowledge_packs.md"
    click n4 "../modules/knowledge_packs.md"
    click n5 "../modules/knowledge_storage_access.md"
    click n6 "../modules/knowledge_storage_lifecycle.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [knowledge_storage](../modules/knowledge_storage.md) | 20 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `PackedKnowledgeStoreReader` | [knowledge_packs](../modules/knowledge_packs.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Capture.charge_metadata` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `open_knowledge_store` | call | [knowledge_packs](../modules/knowledge_packs.md) | 1 |
| `open_knowledge_store` | type_reference | [knowledge_packs](../modules/knowledge_packs.md) | — |
| `physical_objects` | type_reference | [knowledge_packs](../modules/knowledge_packs.md) | — |
| `knowledge_storage_access` | import | [knowledge_storage_access](../modules/knowledge_storage_access.md) | — |
| `_prune_storage` | call | [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md) | 1 |

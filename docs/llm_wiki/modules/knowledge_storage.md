# knowledge_storage Module

**Path:** `src/llm_wiki_engine/knowledge_storage.py`

## Description

Encodes the logical native knowledge model as a bounded root and immutable JSON objects. Owner-based partitions, shared descriptors and indexed references preserve identities and repeated observations. Full reads reconstruct and audit the complete model; selected reads validate consumed records and disclose unverified scope. Byte, object and expansion limits reject incomplete data without claiming full validity.

Lookup aliases use shared concept identity validation in both governed and
ungoverned wikis. Legitimate credential-related page names are accepted. Invalid
coordinates produce storage-specific identity errors with unsafe input omitted
from diagnostics.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_audit` | `audit_logical_records` |
| `.knowledge_envelope` | `INVENTORY_HASH_EXTENSION` |
| `.knowledge_model` | `_parse_bundle`, `_parse_concept`, `_parse_relationship`, `_parse_extensions` |
| `.layout` | `DEFAULT_LAYOUT` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `MutableMapping`, `Callable`, `Iterable`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `canonical_chunks`, `compact_line_bytes`, `scalar_size`, `sha256_digest` |
| `llm_wiki_engine.concept_identity` | `ConceptIdentityError`, `natural_key_for`, `validate_locator` |
| `llm_wiki_engine.contracts` | `SECTION_OWNERSHIP_EXTENSION_KEY`, `TYPED_GRAPH_EXTENSION_KEY`, `GOVERNANCE_EXTENSION_KEY`, `GOVERNANCE_EXTENSION_KEY`, `GOVERNANCE_EXTENSION_KEY` |
| `llm_wiki_engine.integrations` | `attributes` |
| `llm_wiki_engine.knowledge_graph` | `validate_typed_graph_slice`, `_normalise_edge`, `validate_typed_graph_slice` |
| `llm_wiki_engine.section_ownership` | `validate_section_ownership` |
| `re` | `re` |
| `typing` | `Any`, `NoReturn` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/knowledge_storage.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/knowledge_storage.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (62) |
| Outbound | `src` (10) |

> All 71 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [KnowledgeStorageError](../entities/KnowledgeStorageError.md) | 49 | `ValueError` | A storage contract, integrity or bounded-work failure. |
| [KnowledgeStorePlan](../entities/KnowledgeStorePlan.md) | 216 | — | — |
| [_Encoder](../entities/Encoder.md) | 223 | — | — |
| [_TreeBuilder](../entities/TreeBuilder.md) | 249 | — | — |
| [KnowledgeSlice](../entities/KnowledgeSlice.md) | 510 | — | Detached scoped data; deliberately not ValidatedKnowledgeArtifacts. |
| [KnowledgeStoreReader](../entities/KnowledgeStoreReader.md) | 519 | — | Read committed objects through a caller-owned bounded I/O boundary. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `canonical_bytes` | `(value: Any) -> bytes` | — | — |
| `logical_digest` | `(value: Any) -> str` | — | Hash logical JSON without allocating a second monolithic serialization. |
| `_fail` | `(field: str, message: str, code: str = 'storage-invalid') -> NoReturn` | — | — |
| `_fail_limit` | `(field: str, message: str, actual: int, limit: int, *, budget: bool = False) -> NoReturn` | — | — |
| `_selected_collections` | `(collections: Iterable[str] \| None) -> set[str]` | — | Validate a projection before any selected record is materialized. |
| `_fields` | `(value: Any, names: set[str], field: str) -> dict[str, Any]` | — | — |
| `_integer` | `(value: Any, field: str, maximum: int, minimum: int = 0) -> int` | — | — |
| `_text` | `(value: Any, field: str, maximum: int = 16384) -> str` | — | — |
| `_hash` | `(value: Any, field: str) -> str` | — | — |
| `_unique` | `(pairs: list[tuple[str, Any]]) -> dict[str, Any]` | — | — |
| `decode_bytes` | `(raw: bytes, *, limit: int, field: str) -> dict[str, Any]` | — | — |
| `object_path` | `(commitment: str) -> str` | — | — |
| `_descriptor` | `(value: Any, field: str) -> dict[str, Any]` | — | — |
| `_route` | `(owner: str, record_id: str) -> str` | — | — |
| `_owner` | `(concept: Mapping[str, Any]) -> str` | — | — |
| `_node_aliases` | `(node: Any) -> set[str]` | — | — |
| `_concept_aliases` | `(concept: Mapping[str, Any]) -> set[str]` | — | — |
| `build_knowledge_store` | `(payload: Mapping[str, Any], *, target_bytes: int = TARGET_OBJECT_BYTES, objects = None) -> KnowledgeStorePlan` | — | Encode a canonical logical v1 payload after its semantic validation. |
| `parse_store_root` | `(raw: bytes) -> dict[str, Any]` | — | — |
| `_validate_selected_record` | `(collection: str, row: dict[str, Any], value: Any, *, producer = None) -> None` | — | Reuse semantic record owners without issuing a whole-bundle verdict. |

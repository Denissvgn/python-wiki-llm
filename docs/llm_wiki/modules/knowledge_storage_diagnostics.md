# knowledge_storage_diagnostics Module

**Path:** `src/llm_wiki_engine/knowledge_storage_diagnostics.py`

## Description

Reports physical sizes and complete integrity through one native materialization, using statistics captured during that validation. Logical inspection and comparison retain full snapshot validation by default. Explicit selectors provide a separate scoped inspection whose output names its narrower validation boundary.


Storage reporting retains a failed storage-limit result with bounded size observations and an explicit prune-preview recovery route. Quick inspection leaves reachability unknown; a full valid snapshot separates active references from unreferenced candidates, whose bytes are not validated for deletion. Namespace unknowns and incomplete inspection never authorize cleanup.

Logical comparison uses canonical JSON values, preserving Boolean-versus-number distinctions even inside nested extension data. Equivalent records remain independent of physical packing and object-key order. Output item and byte bounds still disclose omitted records or values; a partial result never establishes complete review.

Logical review continuations bind both snapshot commitments, native root locations, operation, selection and canonical ordering. Pages retain global totals and single-response completeness while separately reporting remaining records and enumeration completion. Oversized values or identities can be recovered as exact canonical row bytes through review-bound offset chunks, with full-row hashes and sizes. Every page and chunk repeats its original validation/materialization scope; bounded output does not establish a bounded scan, live freshness or approval.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_artifacts` | `validated_artifact_bytes` |
| `.knowledge_governance` | `GOVERNANCE_FILENAME` |
| `.knowledge_index` | `_model_to_payload` |
| `.knowledge_loader` | `KnowledgeLoadResult`, `load_knowledge_state` |
| `.knowledge_model` | `_concept_to_payload`, `_relationship_to_payload` |
| `.knowledge_packs` | `PACKED_SCHEMAS`, `packed_format`, `PACK_NAME`, `INDEX_NAME`, `INDEX_PAGE_NAME`, `INDEX_PAGE_BYTES`, `MAX_PACK_BYTES`, `MAX_INDEX_BYTES`, `parse_packed_root` |
| `.knowledge_storage` | `GIT_FAILURE_BYTES`, `GIT_WARNING_BYTES`, `MAX_EXPANDED_BYTES`, `MAX_OBJECT_BYTES`, `MAX_READ_OBJECTS`, `MAX_ROOT_BYTES`, `ROOT_FILENAME`, `STORE_SCHEMA`, `KnowledgeStorageError`, `canonical_bytes`, `parse_store_root`, `digest`, `digest`, `digest`, `digest` |
| `.knowledge_storage_access` | `capture_knowledge_slice` |
| `.knowledge_storage_io` | `StorageReadSession`, `_absolute_path`, `read_guarded` |
| `.knowledge_storage_lifecycle` | `stored_object_paths` |
| `.maintenance_protocol` | `ADOPTION_FILENAME` |
| `.manifest_storage` | `OBJECT_NAME`, `OBJECT_LIMIT` |
| `.sync_manifest` | `MANIFEST_FILENAME` |
| `__future__` | `annotations` |
| `base64` | `base64` |
| `binascii` | `binascii` |
| `collections.abc` | `Collection`, `Mapping` |
| `functools` | `partial` |
| `heapq` | `heapq` |
| `json` | `json` |
| `llm_wiki_engine.contracts` | `TYPED_GRAPH_EXTENSION_KEY`, `SECTION_OWNERSHIP_EXTENSION_KEY` |
| `llm_wiki_engine.host` | `current_host` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `threading` | `Event`, `Thread` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/knowledge_storage_diagnostics.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/knowledge_storage_diagnostics.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (6) |
| Outbound | `src` (16) |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `storage_capacity` | `(statistics: Mapping[str, Any], sizes: Collection[int], *, count_files: bool = True) -> list[dict[str, Any]]` | — | Compare a validated wiki with the limits at which ``sync`` and the delivery check stop. |
| `nearly_reached` | `(capacity: list[dict[str, Any]]) -> list[dict[str, Any]]` | — | Return the row of the limit that comes first, once ``CAPACITY_WARNING_PERCENT`` of it are used. |
| `_git_call` | `(root: Path, arguments: list[str], environment: dict[str, str] \| None = None) -> tuple[list[str], dict[str, str]]` | — | Return a Git command and its environment. It never asks, pages, fetches or takes optional locks. |
| `_git` | `(root: Path, arguments: list[str], *, input_bytes: bytes \| None = None, maximum: int = 16777216, environment: dict[str, str] \| None = None) -> tuple[int, bytes]` | — | Drain both pipes with hard byte/time bounds; never invoke a shell. |
| `inspect_git_range` | `(project: str \| Path, *, base: str, head: str, environment: dict[str, str] \| None = None, staged_blobs: frozenset[bytes] = frozenset()) -> dict[str, Any]` | — | Inspect head minus base, including deleted blobs and any pending staged blobs. |
| `storage_report` | `(wiki_dir: str \| Path, *, full: bool = False, git_base: str \| None = None, git_head: str \| None = None, require_referenced: bool = False) -> dict[str, Any]` | — | — |
| `_required_sizes` | `(root: Path, state: KnowledgeLoadResult) -> list[int]` | — | Return the size of each file that a validated wiki needs. |
| `_referenced_storage_report` | `(root, report, *, git_base, git_head)` | — | Audit a stable generation and namespace without performing cleanup. |
| `_retention_recovery` | `(root: Path) -> dict[str, Any]` | — | Offer the maintained preview route, never a size-based cleanup decision. |
| `_storage_report` | `(root: Path, report: dict[str, Any], *, full: bool, git_base: str \| None, git_head: str \| None) -> dict[str, Any]` | — | Inspect within existing bounds; the caller retains storage-limit gaps. |
| `_review_records` | `(wiki_dir: str \| Path) -> tuple[dict[str, Any], dict[str, Any]]` | — | Logical review keys preserve duplicates and avoid physical pack identities. |
| `_review_cursor` | `(review_id: str, offset: int) -> str` | — | — |
| `_review_position` | `(cursor: str, review_id: str, total: int) -> int` | — | — |
| `_review_row` | `(key: str, index: int, current: dict, previous: dict, diff: bool) -> dict[str, Any]` | — | — |
| `_review_record_chunk` | `(row: dict, *, review_id: str, offset: int, max_bytes: int, validation_scope: str) -> dict[str, Any]` | — | Deliver exact canonical row bytes, including identities too large for one page. |
| `review_storage` | `(wiki_dir: str \| Path, *, against: str \| Path \| None = None, limit: int = 100, max_bytes: int = 262144, selectors = None, cursor: str \| None = None, record_index: int \| None = None, review_id: str \| None = None, record_offset: int = 0) -> dict[str, Any]` | — | Page logical snapshots or recover an exact row under the same output bounds. |

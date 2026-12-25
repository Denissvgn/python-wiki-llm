# inventory_trust Module

**Path:** `src/llm_wiki_cli/services/inventory_trust.py`

## Description

Private, expendable receipts for ordinary (non-authoritative) extraction.

Never treat digests transported with the inventory as attestations. Keep only
digests issued locally, separately from the checkout and cache destination.
The OS user and their private temporary files are trusted. A same-user process
with access to these receipts has the same authority as the local extractor.
Sync and implementation evidence instead require validated wiki commitments.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `hashlib` | `hashlib` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_guarded_bytes`, `ensure_guarded_directory` |
| `llm_wiki_engine.host` | `current_host` |
| `llm_wiki_engine.io` | `first_unsafe_path_component` |
| `llm_wiki_engine.knowledge_storage_io` | `read_guarded` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `os` | `os` |
| `pathlib` | `Path` |
| `stat` | `stat` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/extraction_service.py"]
    n1["src/llm_wiki_cli/services/inventory_trust.py"]
    n2["src/llm_wiki_engine/filesystem_guard.py"]
    n3["src/llm_wiki_engine/host.py"]
    n4["src/llm_wiki_engine/io.py"]
    n5["src/llm_wiki_engine/knowledge_storage_io.py"]
    n6["src/llm_wiki_engine/layout.py"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n4 --> n3
    n5 --> n2
    n5 --> n4
    click n0 "../modules/extraction_service.md"
    click n1 "../modules/inventory_trust.md"
    click n2 "../modules/filesystem_guard.md"
    click n3 "../modules/host.md"
    click n4 "../modules/io.md"
    click n5 "../modules/knowledge_storage_io.md"
    click n6 "../modules/layout.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [extraction_service](../modules/extraction_service.md) |
| Outbound | [filesystem_guard](../modules/filesystem_guard.md) |
| Outbound | [host](../modules/host.md) |
| Outbound | [io](../modules/io.md) |
| Outbound | [knowledge_storage_io](../modules/knowledge_storage_io.md) |
| Outbound | [layout](../modules/layout.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_private_directory` | `() -> Path` | — | — |
| `_slot` | `(source: Path, cache: Path, *, create: bool) -> tuple[Path, bytes]` | — | — |
| `read_receipts` | `(source: Path, cache: Path) -> frozenset[str]` | — | Read bounded, fixed-size local commitments. Absence is an ordinary miss. |
| `write_receipts` | `(source: Path, cache: Path, hashes: set[str]) -> bool` | — | Replace one private slot atomically after successful cache publication. |

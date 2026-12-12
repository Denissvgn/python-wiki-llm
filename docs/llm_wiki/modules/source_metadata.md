# source_metadata Module

**Path:** `src/llm_wiki_engine/source_metadata.py`

## Description

Bounded source metadata and independently recoverable classification details.

Only source fields and their commitments are handled here. Packet validation
owns native ordering, full packet integrity and envelope semantics. None of
these operations read the repository or evaluate freshness.

## Imports

| Source | Symbols |
|--------|---------|
| `.canonical_json` | `compact_bytes`, `compact_line_bytes`, `sha256_digest` |
| `.context_request_format` | `CONTEXT_KNOWLEDGE_CONCEPT_LIMIT`, `CONTEXT_KNOWLEDGE_PAGE_LIMIT` |
| `.contracts` | `CONTEXT_METADATA_DETAILS_SCHEMA_VERSION`, `QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION` |
| `.validation` | `portable_path_key`, `require_repository_relative_path`, `require_sha256` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Mapping` |
| `json` | `json` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/api.py"]
    n1["src/llm_wiki_cli/services/context_budget.py"]
    n2["src/llm_wiki_cli/services/context_metadata_export.py"]
    n3["src/llm_wiki_engine/canonical_json.py"]
    n4["src/llm_wiki_engine/context_budget_format.py"]
    n5["src/llm_wiki_engine/context_packet.py"]
    n6["src/llm_wiki_engine/context_request_format.py"]
    n7["src/llm_wiki_engine/contracts.py"]
    n8["src/llm_wiki_engine/source_metadata.py"]
    n9["src/llm_wiki_engine/validation.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n7
    n2 --> n8
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n6 --> n3
    n6 --> n7
    n8 --> n3
    n8 --> n6
    n8 --> n7
    n8 --> n9
    click n0 "../modules/api.md"
    click n1 "../modules/context_budget.md"
    click n2 "../modules/context_metadata_export.md"
    click n3 "../modules/canonical_json.md"
    click n4 "../modules/context_budget_format.md"
    click n5 "../modules/context_packet.md"
    click n6 "../modules/context_request_format.md"
    click n7 "../modules/llm_wiki_engine_contracts.md"
    click n8 "../modules/source_metadata.md"
    click n9 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [api](../modules/api.md) |
| Inbound | [context_budget](../modules/context_budget.md) |
| Inbound | [context_metadata_export](../modules/context_metadata_export.md) |
| Inbound | [context_budget_format](../modules/context_budget_format.md) |
| Inbound | [context_packet](../modules/context_packet.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |
| Outbound | [context_request_format](../modules/context_request_format.md) |
| Outbound | [llm_wiki_engine_contracts](../modules/llm_wiki_engine_contracts.md) |
| Outbound | [validation](../modules/validation.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SourceMetadataError](../entities/SourceMetadataError.md) | 35 | `ValueError` | Invalid source projection, classification or detail commitment. |
| [SourceMetadataProjection](../entities/SourceMetadataProjection.md) | 161 | — | Copy, validate and hash the full filtered classification once per capture. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_mapping` | `(value: object, field: str) -> Mapping[str, Any]` | — | — |
| `_digest` | `(value: object, field: str) -> str` | — | — |
| `_hash` | `(domain: str, value: object) -> str` | — | — |
| `changes_digest` | `(changes: Mapping[str, Any]) -> str` | — | Bind the complete resolved changes object after envelope shape checks. |
| `_bindings` | `(basis: Mapping[str, Any]) -> dict[str, str]` | — | — |
| `_tier` | `(value: object, field: str) -> str` | — | — |
| `_source_path` | `(path: str, field: str) -> str` | — | — |
| `_validate_paths` | `(paths: set[str], field: str) -> None` | — | — |
| `_visible` | `(files: Mapping[str, Any], knowledge: Mapping[str, Any]) -> tuple[dict[str, str], list[str]]` | — | — |
| `_counts` | `(priorities: Mapping[str, str]) -> dict[str, int]` | — | — |
| `_check_size` | `(metadata: Mapping[str, Any]) -> None` | — | — |
| `_classification` | `(value: object) -> dict[str, str]` | — | — |
| `_priorities_digest` | `(priorities: dict[str, str]) -> str` | — | — |
| `_details_digest` | `(bindings: Mapping[str, str], priorities_digest: str, omitted: list[str]) -> str` | — | — |
| `_count` | `(value: object, field: str) -> int` | — | — |
| `_histogram` | `(value: object, field: str) -> dict[str, int]` | — | — |
| `_validate_bounds` | `(response: Mapping[str, Any], returned: Mapping[str, str], omitted: int) -> None` | — | — |
| `validate_source_metadata` | `(response: Mapping[str, Any], *, basis: Mapping[str, Any] \| None = None) -> dict[str, str]` | — | Check all visible source invariants and return the native ordering lookup. |
| `recover_source_metadata` | `(packet: Mapping[str, Any], source_priorities: Mapping[str, str]) -> dict[str, Any]` | — | Reconstruct details from a validated compact packet and full classification. |
| `_record` | `(details: Mapping[str, Any] \| bytes) -> Mapping[str, Any]` | — | — |
| `_verify_line` | `(details: Mapping[str, Any] \| bytes, expected: Mapping[str, Any]) -> None` | — | — |
| `validate_source_metadata_details` | `(details: Mapping[str, Any] \| bytes) -> None` | — | Check record consistency alone, without claiming agreement with a packet. |
| `verify_source_metadata_details` | `(packet: Mapping[str, Any], details: Mapping[str, Any] \| bytes) -> None` | — | Verify a full record against a validated packet, including exact wire bytes. |

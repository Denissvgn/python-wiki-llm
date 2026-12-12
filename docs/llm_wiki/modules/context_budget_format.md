# context_budget_format Module

**Path:** `src/llm_wiki_engine/context_budget_format.py`

## Description

Offline format checks for v3 and v4 budgeted context responses.

A response is a budgeted context envelope, a request or knowledge error, or
a cannot-fit refusal. These checks read no repository, wiki, knowledge state or
token counter. A compact envelope additionally binds its changes and
accounting to the normalized request and basis in its v3 packet. Comparing
with the caller's request and recounting emitted text require the caller's
request and the named counter.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `context_packet`, `context_response_format` |
| `__future__` | `annotations` |
| `collections.abc` | `Mapping` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `llm_wiki_engine` | `context_request_format` |
| `llm_wiki_engine.contracts` | `CONTEXT_BUDGET_PROTOCOL_VERSION`, `CONTEXT_COMPACT_PROTOCOL_VERSION`, `CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION`, `CONTEXT_KNOWLEDGE_PROTOCOL_VERSION` |
| `llm_wiki_engine.source_metadata` | `SOURCE_METADATA_MAX_BYTES`, `changes_digest` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/api.py"]
    n1["src/llm_wiki_cli/engine/__init__.py"]
    n2["src/llm_wiki_cli/services/context_budget.py"]
    n3["src/llm_wiki_cli/services/context_metadata_export.py"]
    n4["src/llm_wiki_engine/context_budget_format.py"]
    n5["src/llm_wiki_engine/context_packet.py"]
    n6["src/llm_wiki_engine/context_request_format.py"]
    n7["src/llm_wiki_engine/context_response_format.py"]
    n8["src/llm_wiki_engine/contracts.py"]
    n9["src/llm_wiki_engine/source_metadata.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n8
    n0 --> n9
    n1 --> n4
    n1 --> n7
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n8
    n2 --> n9
    n3 --> n2
    n3 --> n4
    n3 --> n8
    n3 --> n9
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n5 --> n6
    n5 --> n8
    n5 --> n9
    n6 --> n8
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n9 --> n6
    n9 --> n8
    click n0 "../modules/api.md"
    click n1 "../modules/engine___init__.md"
    click n2 "../modules/context_budget.md"
    click n3 "../modules/context_metadata_export.md"
    click n4 "../modules/context_budget_format.md"
    click n5 "../modules/context_packet.md"
    click n6 "../modules/context_request_format.md"
    click n7 "../modules/context_response_format.md"
    click n8 "../modules/llm_wiki_engine_contracts.md"
    click n9 "../modules/source_metadata.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [api](../modules/api.md) |
| Inbound | [engine___init__](../modules/engine___init__.md) |
| Inbound | [context_budget](../modules/context_budget.md) |
| Inbound | [context_metadata_export](../modules/context_metadata_export.md) |
| Outbound | [context_packet](../modules/context_packet.md) |
| Outbound | [context_request_format](../modules/context_request_format.md) |
| Outbound | [context_response_format](../modules/context_response_format.md) |
| Outbound | [llm_wiki_engine_contracts](../modules/llm_wiki_engine_contracts.md) |
| Outbound | [source_metadata](../modules/source_metadata.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [BudgetedContextResponseError](../entities/BudgetedContextResponseError.md) | 90 | `ValueError` | A budgeted context response does not follow its declared format. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `validate_budgeted_context_response` | `(document: object) -> None` | — | Raise ``BudgetedContextResponseError`` unless *document* is a valid v3 or v4 response. |
| `_validate` | `(document: object) -> None` | — | — |
| `_validate_success` | `(data: Mapping[str, Any]) -> None` | — | — |
| `_accounting` | `(value: object, field: str) -> Mapping[str, Any]` | — | — |
| `_validate_changes` | `(value: object, *, compact: bool) -> Mapping[str, Any] \| None` | — | — |
| `_portable_paths` | `(value: object, field: str) -> list[str]` | — | — |
| `_validate_context` | `(value: object) -> None` | — | — |
| `_validate_packet` | `(value: object, *, compact: bool) -> Mapping[str, Any]` | — | — |
| `_validate_compact_bindings` | `(envelope: Mapping[str, Any], packet: Mapping[str, Any], requested: Mapping[str, Any] \| None) -> None` | — | — |
| `_validate_metadata` | `(value: object) -> None` | — | — |
| `_validate_error` | `(data: Mapping[str, Any]) -> None` | — | — |
| `_validate_refusal` | `(data: Mapping[str, Any]) -> None` | — | — |
| `_validate_native` | `(value: object, field: str, *, compact: bool) -> None` | — | — |
| `_object` | `(value: object, field: str) -> Mapping[str, Any]` | — | — |
| `_exact` | `(value: Mapping[str, Any], required: set[str] \| frozenset[str], optional: set[str] \| frozenset[str], field: str) -> None` | — | — |
| `_text` | `(value: object, field: str) -> None` | — | — |
| `_sha256` | `(value: object, field: str) -> None` | — | — |

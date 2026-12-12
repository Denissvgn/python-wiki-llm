# packet_field_policy Module

**Path:** `src/llm_wiki_engine/packet_field_policy.py`

## Description

Explicit field/key spaces for the frozen qualified-packet path policy.

This describes classification coverage, not a new wire schema or a sharing
admission policy. Semantic validation remains in context_packet. Open inventory
and legacy enrichment JSON are deliberate delegation boundaries; they retain
the existing structural-path/URI rules for their nested string fields.

## Imports

| Source | Symbols |
|--------|---------|
| `.contracts` | `CONTEXT_COMPACT_PROTOCOL_VERSION`, `CONTEXT_KNOWLEDGE_PROTOCOL_VERSION`, `QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION`, `QUALIFIED_CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `types` | `MappingProxyType` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_engine/context_packet.py"]
    n1["src/llm_wiki_engine/contracts.py"]
    n2["src/llm_wiki_engine/packet_field_policy.py"]
    n0 --> n1
    n0 --> n2
    n2 --> n1
    click n0 "../modules/context_packet.md"
    click n1 "../modules/llm_wiki_engine_contracts.md"
    click n2 "../modules/packet_field_policy.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [context_packet](../modules/context_packet.md) |
| Outbound | [llm_wiki_engine_contracts](../modules/llm_wiki_engine_contracts.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [FieldPolicy](../entities/FieldPolicy.md) | 23 | — | — |
| [UnclassifiedPacketField](../entities/UnclassifiedPacketField.md) | 31 | `ValueError` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `classify_string` | `(pointer: tuple[str, ...]) -> str` | — | Classify a string after its fixed/delegated field space was admitted. |
| `_record` | `(names: str = '', /, **children: FieldPolicy) -> FieldPolicy` | — | — |
| `_list` | `(item: FieldPolicy = SCALAR) -> FieldPolicy` | — | — |
| `_mapping` | `(item: FieldPolicy, *, keys: str) -> FieldPolicy` | — | — |
| `_json` | `(reason: str) -> FieldPolicy` | — | — |
| `packet_policy` | `(version: int) -> FieldPolicy` | — | — |
| `validate_field_coverage` | `(value: Mapping[str, Any]) -> None` | — | — |
| `field_policy_manifest` | `() -> dict[str, Any]` | — | Enumerate every fixed field and deliberately open key space for review. |

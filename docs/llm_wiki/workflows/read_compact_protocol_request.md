# read_compact_protocol_request

**Entry point:** `context_service._read_compact_protocol_request`
**Modules involved:** [context_packet_builder](../modules/context_packet_builder.md), [context_request_format](../modules/context_request_format.md), [context_service](../modules/context_service.md), [request_json](../modules/request_json.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `request_json.parse_request`
2. `context_request_format.ProtocolRequestError`
3. `context_request_format._validate_protocol_request`
4. `context_packet_builder.describe_context_packet_error`
5. `context_request_format.ProtocolRequestError`

## Touches

- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [context_service](../modules/context_service.md)
- [request_json](../modules/request_json.md)

## Behavior

This workflow starts at `context_service._read_compact_protocol_request`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

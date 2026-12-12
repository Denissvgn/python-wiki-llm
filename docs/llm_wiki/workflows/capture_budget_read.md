# capture_budget_read

**Entry point:** `context_budget.capture_budget_read`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [change_selection](../modules/change_selection.md), [context_budget](../modules/context_budget.md), [context_packet_builder](../modules/context_packet_builder.md), [context_request_format](../modules/context_request_format.md), [domain_pack](../modules/domain_pack.md)

> Resolve the normalized request's effective changes in a single guarded read.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `domain_pack.uses_builtin_context_source`
2. `context_packet_builder.ContextPacketUnavailableError`
3. `context_packet_builder.capture_context_read`
4. `change_selection.select_changes`
5. `change_selection.affected_page_map`
6. `canonical_json.sha256_digest`
7. `canonical_json.compact_bytes`
8. `context_request_format.portable_path`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [context_budget](../modules/context_budget.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [domain_pack](../modules/domain_pack.md)

## Behavior

This workflow starts at `context_budget.capture_budget_read`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

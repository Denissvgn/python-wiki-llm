# compact_packet_basis

**Entry point:** `context_budget.compact_packet_basis`
**Modules involved:** [context_budget](../modules/context_budget.md), [context_packet_builder](../modules/context_packet_builder.md), [context_request_format](../modules/context_request_format.md), [source_metadata](../modules/source_metadata.md)

> Compute the same selection and snapshot binding for fitting and recovery.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `context_packet_builder._packet_basis`
2. `context_request_format.budget_request_identity`
3. `source_metadata.changes_digest`

## Touches

- [context_budget](../modules/context_budget.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [context_request_format](../modules/context_request_format.md)
- [source_metadata](../modules/source_metadata.md)

## Behavior

This workflow starts at `context_budget.compact_packet_basis`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

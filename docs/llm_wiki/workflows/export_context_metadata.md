# export_context_metadata

**Entry point:** `context_metadata_export.export_context_metadata`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [context_budget](../modules/context_budget.md), [context_metadata_export](../modules/context_metadata_export.md), [context_packet_builder](../modules/context_packet_builder.md), [filesystem_guard](../modules/filesystem_guard.md), [helper_runtime](../modules/helper_runtime.md), [publication_snapshot](../modules/publication_snapshot.md), [source_metadata](../modules/source_metadata.md)

> Recover and atomically write a new private detail record.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `helper_runtime.helper_operation`
2. `context_budget.capture_budget_read`
3. `context_budget.compact_packet_basis`
4. `source_metadata.recover_source_metadata`
5. `context_packet_builder.captured_source_priorities`
6. `canonical_json.compact_line_bytes`
7. `publication_snapshot.assert_bootstrap_output_excluded`
8. `context_budget.assert_budget_read_unchanged`
9. `filesystem_guard.atomic_write_private_bytes`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [context_budget](../modules/context_budget.md)
- [context_metadata_export](../modules/context_metadata_export.md)
- [context_packet_builder](../modules/context_packet_builder.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [helper_runtime](../modules/helper_runtime.md)
- [publication_snapshot](../modules/publication_snapshot.md)
- [source_metadata](../modules/source_metadata.md)

## Behavior

This workflow starts at `context_metadata_export.export_context_metadata`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

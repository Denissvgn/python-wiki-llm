# manifest_changed

**Entry point:** `drift_ownership._manifest_changed`
**Modules involved:** [drift_owners](../modules/drift_owners.md), [drift_ownership](../modules/drift_ownership.md), [source_selection](../modules/source_selection.md), [sync_analysis](../modules/sync_analysis.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_selection.validate_persisted_source_selection_identity`
2. `drift_owners._generator_inventory`
3. `sync_analysis.compute_sync_diff`

## Touches

- [drift_owners](../modules/drift_owners.md)
- [drift_ownership](../modules/drift_ownership.md)
- [source_selection](../modules/source_selection.md)
- [sync_analysis](../modules/sync_analysis.md)

## Behavior

This workflow starts at `drift_ownership._manifest_changed`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

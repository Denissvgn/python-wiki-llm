# save_inventory_cache

**Entry point:** `extraction_service._save_inventory_cache`
**Modules involved:** [extraction_service](../modules/extraction_service.md), [inventory_cache](../modules/inventory_cache.md), [inventory_trust](../modules/inventory_trust.md), [source_snapshot](../modules/source_snapshot.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_snapshot.source_snapshot_inputs_match_current_files`
2. `source_snapshot.SourceSnapshotMutationError`
3. `inventory_cache.extraction_bundle_hash`
4. `inventory_trust.write_receipts`

## Touches

- [extraction_service](../modules/extraction_service.md)
- [inventory_cache](../modules/inventory_cache.md)
- [inventory_trust](../modules/inventory_trust.md)
- [source_snapshot](../modules/source_snapshot.md)

## Behavior

This workflow starts at `extraction_service._save_inventory_cache`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# range_sync_options

**Entry point:** `sync_range._range_sync_options`
**Modules involved:** [extraction_jobs](../modules/extraction_jobs.md), [inventory_cache](../modules/inventory_cache.md), [sync_range](../modules/sync_range.md), [sync_runtime](../modules/sync_runtime.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_runtime._SyncRunOptions`
2. `inventory_cache.InventoryCacheOptions`
3. `extraction_jobs.extraction_job_request_for`

## Touches

- [extraction_jobs](../modules/extraction_jobs.md)
- [inventory_cache](../modules/inventory_cache.md)
- [sync_range](../modules/sync_range.md)
- [sync_runtime](../modules/sync_runtime.md)

## Behavior

This workflow starts at `sync_range._range_sync_options`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

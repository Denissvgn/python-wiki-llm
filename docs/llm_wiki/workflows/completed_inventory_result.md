# completed_inventory_result

**Entry point:** `extraction_service._completed_inventory_result`
**Modules involved:** [analysis_capture](../modules/analysis_capture.md), [extraction_service](../modules/extraction_service.md), [inventory_cache](../modules/inventory_cache.md), [progress](../modules/progress.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `progress.record_counts`
2. `inventory_cache.InventoryCacheStats`
3. `progress.record_counts`
4. `analysis_capture.capture_analysis`
5. `inventory_cache.provider_inputs`

## Touches

- [analysis_capture](../modules/analysis_capture.md)
- [extraction_service](../modules/extraction_service.md)
- [inventory_cache](../modules/inventory_cache.md)
- [progress](../modules/progress.md)

## Behavior

This workflow starts at `extraction_service._completed_inventory_result`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

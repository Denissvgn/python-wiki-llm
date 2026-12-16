# inventory

**Entry point:** `drift_snapshots._inventory`
**Modules involved:** [analysis_capture](../modules/analysis_capture.md), [drift_admission](../modules/drift_admission.md), [drift_snapshots](../modules/drift_snapshots.md), [extraction_service](../modules/extraction_service.md), [helper_runtime](../modules/helper_runtime.md), [host](../modules/host.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_admission.ExtractionPlan`
2. `helper_runtime.prepared_helper_operation`
3. `host.using_host`
4. `analysis_capture.capture_analysis`
5. `extraction_service.get_inventory_result`
6. `extraction_service.InventoryRequest`
7. `drift_admission.ExtractionPlan.reconcile`

## Touches

- [analysis_capture](../modules/analysis_capture.md)
- [drift_admission](../modules/drift_admission.md)
- [drift_snapshots](../modules/drift_snapshots.md)
- [extraction_service](../modules/extraction_service.md)
- [helper_runtime](../modules/helper_runtime.md)
- [host](../modules/host.md)

## Behavior

This workflow starts at `drift_snapshots._inventory`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

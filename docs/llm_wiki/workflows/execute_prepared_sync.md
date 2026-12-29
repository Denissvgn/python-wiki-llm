# execute_prepared_sync

**Entry point:** `sync_runtime._execute_prepared_sync`
**Modules involved:** [historical_retirement](../modules/historical_retirement.md), [host](../modules/host.md), [sync_recovery](../modules/sync_recovery.md), [sync_runtime](../modules/sync_runtime.md), [sync_transition_execution](../modules/sync_transition_execution.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `host.emit`
2. `historical_retirement.confirm_absence`
3. `sync_transition_execution.PageTransitionExecution`
4. `historical_retirement.check_prior_pages`
5. `sync_transition_execution.preview_maintenance_preimages`
6. `sync_recovery.preflight_sync_pages`
7. `historical_retirement.confirm_absence`

## Touches

- [historical_retirement](../modules/historical_retirement.md)
- [host](../modules/host.md)
- [sync_recovery](../modules/sync_recovery.md)
- [sync_runtime](../modules/sync_runtime.md)
- [sync_transition_execution](../modules/sync_transition_execution.md)

## Behavior

This workflow starts at `sync_runtime._execute_prepared_sync`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

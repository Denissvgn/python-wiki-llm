# plan_captured_range

**Entry point:** `sync_range._plan_captured_range`
**Modules involved:** [drift_content](../modules/drift_content.md), [sync_guards](../modules/sync_guards.md), [sync_range](../modules/sync_range.md), [sync_runtime](../modules/sync_runtime.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_runtime._prepare_sync_run`
2. `sync_runtime._failed_guard_plan`
3. `sync_runtime._sync_guard_plan`
4. `sync_runtime._unverified_owner`
5. `sync_guards.SyncGuard`
6. `drift_content.verify_generated_content`
7. `sync_runtime._simulate_sync_dry_run`
8. `sync_runtime._failed_guard_plan`

## Touches

- [drift_content](../modules/drift_content.md)
- [sync_guards](../modules/sync_guards.md)
- [sync_range](../modules/sync_range.md)
- [sync_runtime](../modules/sync_runtime.md)

## Behavior

This workflow starts at `sync_range._plan_captured_range`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

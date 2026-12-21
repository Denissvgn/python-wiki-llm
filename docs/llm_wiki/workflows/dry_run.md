# dry_run

**Entry point:** `large_draft_preview._dry_run`
**Modules involved:** [drift_snapshots](../modules/drift_snapshots.md), [host](../modules/host.md), [large_draft_preview](../modules/large_draft_preview.md), [maintenance_protocol](../modules/maintenance_protocol.md), [sync_guards](../modules/sync_guards.md), [sync_runtime](../modules/sync_runtime.md), [sync_service](../modules/sync_service.md)

> Use V01's ordinary planner on the sealed target with no checkout authority.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_guards.SyncGuardPlan`
2. `sync_guards.SyncGuardPlan`
3. `host.using_host`
4. `drift_snapshots._PrivateHost`
5. `host.current_host`
6. `host.discarding_output`
7. `sync_runtime._sync_run_options_from_request`
8. `sync_service.SyncRequest`
9. `maintenance_protocol.maintenance_write_operation`
10. `sync_runtime._prepare_sync_run`
11. `sync_runtime._sync_guard_plan`
12. `sync_runtime._simulate_sync_dry_run`
13. `sync_runtime._failed_guard_plan`
14. `sync_guards.SyncGuardPlan`
15. `sync_guards.SyncGuard`

## Touches

- [drift_snapshots](../modules/drift_snapshots.md)
- [host](../modules/host.md)
- [large_draft_preview](../modules/large_draft_preview.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [sync_guards](../modules/sync_guards.md)
- [sync_runtime](../modules/sync_runtime.md)
- [sync_service](../modules/sync_service.md)

## Behavior

This workflow starts at `large_draft_preview._dry_run`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

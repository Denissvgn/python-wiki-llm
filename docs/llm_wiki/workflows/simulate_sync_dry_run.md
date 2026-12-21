# simulate_sync_dry_run

**Entry point:** `sync_runtime._simulate_sync_dry_run`
**Modules involved:** [drift_projection](../modules/drift_projection.md), [host](../modules/host.md), [sync_recovery](../modules/sync_recovery.md), [sync_runtime](../modules/sync_runtime.md)

> Optionally expose source expectations and actual pages from a successful preview.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `host.emit`
2. `sync_recovery.check_staging_space`
3. `drift_projection.project_inventory`
4. `drift_projection.SyncProjection`
5. `drift_projection.staged_source_pages`
6. `host.emit`
7. `host.emit`

## Touches

- [drift_projection](../modules/drift_projection.md)
- [host](../modules/host.md)
- [sync_recovery](../modules/sync_recovery.md)
- [sync_runtime](../modules/sync_runtime.md)

## Behavior

This workflow starts at `sync_runtime._simulate_sync_dry_run`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

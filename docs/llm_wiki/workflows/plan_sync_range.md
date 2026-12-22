# plan_sync_range

**Entry point:** `sync_range.plan_sync_range`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_snapshots](../modules/drift_snapshots.md), [host](../modules/host.md), [progress](../modules/progress.md), [sync_range](../modules/sync_range.md), [sync_runtime](../modules/sync_runtime.md)

> Plan from a trusted accepted Git commit, never from a caller-selected subset.

Both endpoints are always extracted cold. Narrowing only concerns attribution
and section discovery. The reference preview always uses the entire inventory.
Missing history cannot be recovered from cache or a head-supplied manifest.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `change_selection._safe_diff_path`
2. `change_selection.parse_diff_range`
3. `change_selection.select_diff_range`
4. `change_selection._resolve_endpoint`
5. `change_selection.select_diff_range`
6. `drift_snapshots.open_drift_snapshots`
7. `host.using_host`
8. `drift_snapshots._PrivateHost`
9. `host.current_host`
10. `host.discarding_output`
11. `progress.with_progress`
12. `sync_runtime._failed_guard_plan`
13. `change_selection._resolve_endpoint`
14. `sync_runtime._unverified_owner`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_snapshots](../modules/drift_snapshots.md)
- [host](../modules/host.md)
- [progress](../modules/progress.md)
- [sync_range](../modules/sync_range.md)
- [sync_runtime](../modules/sync_runtime.md)

## Behavior

This workflow starts at `sync_range.plan_sync_range`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

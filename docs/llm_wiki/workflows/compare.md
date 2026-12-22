# compare

**Entry point:** `drift_action._compare`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_action](../modules/drift_action.md), [drift_check](../modules/drift_check.md), [drift_ownership](../modules/drift_ownership.md), [drift_snapshots](../modules/drift_snapshots.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `change_selection.select_diff_range`
2. `drift_ownership.AcceptedPolicy`
3. `drift_ownership.Change`
4. `drift_check._trusted_helpers`
5. `drift_snapshots.open_drift_snapshots`
6. `drift_ownership.evaluate_ownership`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_action](../modules/drift_action.md)
- [drift_check](../modules/drift_check.md)
- [drift_ownership](../modules/drift_ownership.md)
- [drift_snapshots](../modules/drift_snapshots.md)

## Behavior

This workflow starts at `drift_action._compare`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

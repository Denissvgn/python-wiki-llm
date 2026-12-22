# preview_large_draft

**Entry point:** `large_draft_preview.preview_large_draft`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [change_selection](../modules/change_selection.md), [drift_snapshots](../modules/drift_snapshots.md), [large_draft_preview](../modules/large_draft_preview.md), [sync_guards](../modules/sync_guards.md)

> Compute a private review disposition. Missing evidence never admits a draft.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `change_selection.GitRangeSelection`
2. `drift_snapshots.open_drift_snapshots`
3. `sync_guards.SyncGuardPlan`
4. `canonical_json.compact_bytes`
5. `canonical_json.compact_bytes`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [drift_snapshots](../modules/drift_snapshots.md)
- [large_draft_preview](../modules/large_draft_preview.md)
- [sync_guards](../modules/sync_guards.md)

## Behavior

This workflow starts at `large_draft_preview.preview_large_draft`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

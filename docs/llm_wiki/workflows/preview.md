# preview

**Entry point:** `large_draft_preview._preview`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_ownership](../modules/drift_ownership.md), [large_draft_policy](../modules/large_draft_policy.md), [large_draft_preview](../modules/large_draft_preview.md), [source_selection](../modules/source_selection.md), [sync_guards](../modules/sync_guards.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_selection.locate_exact_repository_path`
2. `drift_ownership.evaluate_ownership`
3. `large_draft_policy._output_guards`
4. `sync_guards.SyncGuard`
5. `sync_guards.SyncGuard`
6. `sync_guards.SyncGuard`
7. `sync_guards.SyncGuard`
8. `sync_guards.SyncGuard`
9. `sync_guards.SyncGuard`
10. `sync_guards.SyncGuard`
11. `sync_guards.SyncGuard`
12. `sync_guards.SyncGuard`
13. `sync_guards.SyncGuard`
14. `sync_guards.SyncGuard`
15. `large_draft_policy._assess`
16. `canonical_json.sha256_digest`
17. `canonical_json.compact_bytes`
18. `canonical_json.sha256_digest`
19. `canonical_json.compact_bytes`
20. `canonical_json.sha256_digest`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_ownership](../modules/drift_ownership.md)
- [large_draft_policy](../modules/large_draft_policy.md)
- [large_draft_preview](../modules/large_draft_preview.md)
- [source_selection](../modules/source_selection.md)
- [sync_guards](../modules/sync_guards.md)

## Behavior

This workflow starts at `large_draft_preview._preview`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

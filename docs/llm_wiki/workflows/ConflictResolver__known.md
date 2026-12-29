# ConflictResolver__known

**Entry point:** `wiki_merge.ConflictResolver._known`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [merge_conflicts](../modules/merge_conflicts.md), [source_retirement](../modules/source_retirement.md), [sync_manifest](../modules/sync_manifest.md), [wiki_merge](../modules/wiki_merge.md)

> Collect what a sync of any side has written for these classes or modules, the current source first.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_manifest.generated_semantics_for_file`
2. `sync_manifest.generated_semantics_for_file`
3. `source_retirement.historical_entity_semantics`
4. `sync_manifest.ManifestPageSource`
5. `merge_conflicts.known_texts`
6. `bootstrap_runtime.shown_semantics`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_manifest](../modules/sync_manifest.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge.ConflictResolver._known`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

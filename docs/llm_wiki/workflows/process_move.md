# process_move

**Entry point:** `drift_history._process_move`
**Modules involved:** [drift_history](../modules/drift_history.md), [drift_report](../modules/drift_report.md), [entrypoints](../modules/entrypoints.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_report._require`
2. `wiki_surface.canonical_path`
3. `entrypoints._slug`
4. `drift_report._require`
5. `wiki_surface.canonical_path`
6. `entrypoints._slug`
7. `drift_report._require`
8. `workflow_migration.has_generated_surface_shape`

## Touches

- [drift_history](../modules/drift_history.md)
- [drift_report](../modules/drift_report.md)
- [entrypoints](../modules/entrypoints.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `drift_history._process_move`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

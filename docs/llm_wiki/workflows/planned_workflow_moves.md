# planned_workflow_moves

**Entry point:** `sync_runtime._planned_workflow_moves`
**Modules involved:** [io](../modules/io.md), [sync_runtime](../modules/sync_runtime.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Return renamed pages, and pages whose name another function takes over.

Only a committed file owner and a matching generated header can move prose.
``merged_pages`` have them in the index of a merged branch.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `workflow_migration.WorkflowDestination`
2. `validation.portable_path_key`
3. `validation.portable_path_key`
4. `validation.portable_path_key`
5. `validation.portable_path_key`
6. `wiki_surface.canonical_path`
7. `io.read_md`
8. `validation.portable_path_key`
9. `workflow_migration.has_generated_surface_shape`
10. `workflow_migration.recorded_workflow`
11. `validation.portable_path_key`
12. `workflow_migration.continues_workflow`
13. `workflow_migration.has_generated_surface_shape`
14. `validation.portable_path_key`
15. `validation.portable_path_key`
16. `io.read_md`
17. `workflow_migration.has_generated_surface_shape`
18. `validation.portable_path_key`
19. `validation.portable_path_key`

## Touches

- [io](../modules/io.md)
- [sync_runtime](../modules/sync_runtime.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `sync_runtime._planned_workflow_moves`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

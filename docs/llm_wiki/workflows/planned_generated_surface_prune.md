# planned_generated_surface_prune

**Entry point:** `sync_runtime._planned_generated_surface_prune`
**Modules involved:** [extraction_service](../modules/extraction_service.md), [io](../modules/io.md), [sync_runtime](../modules/sync_runtime.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Prove managed live workflows and generated pages absent from the live set.

``merged_pages`` are those that only the index of a merged branch names, each
with the file of its function.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `extraction_service.get_call_graph`
2. `wiki_surface.canonical_path`
3. `wiki_surface.canonical_path`
4. `wiki_surface.canonical_path`
5. `wiki_surface.PageKind`
6. `io.read_md`
7. `wiki_surface.PageKind`
8. `workflow_migration.has_generated_surface_shape`
9. `workflow_migration.has_neutral_generated_behavior`
10. `wiki_surface.canonical_path`
11. `wiki_surface.canonical_path`
12. `wiki_surface.PageKind`
13. `io.read_md`
14. `workflow_migration.has_generated_surface_shape`
15. `workflow_migration.has_neutral_generated_behavior`

## Touches

- [extraction_service](../modules/extraction_service.md)
- [io](../modules/io.md)
- [sync_runtime](../modules/sync_runtime.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `sync_runtime._planned_generated_surface_prune`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# regenerate_workflow_pages

**Entry point:** `sync_runtime._regenerate_workflow_pages`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [extraction_service](../modules/extraction_service.md), [host](../modules/host.md), [io](../modules/io.md), [maintenance_protocol](../modules/maintenance_protocol.md), [sync_runtime](../modules/sync_runtime.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Refresh proven generated workflows and create explicitly planned pages.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `extraction_service.get_call_graph`
2. `wiki_surface.canonical_path`
3. `io.read_md`
4. `bootstrap_runtime._generate_workflow_md`
5. `workflow_migration.has_neutral_generated_behavior`
6. `host.emit`
7. `maintenance_protocol.unlink_maintenance_page`
8. `host.emit`
9. `host.emit`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [extraction_service](../modules/extraction_service.md)
- [host](../modules/host.md)
- [io](../modules/io.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [sync_runtime](../modules/sync_runtime.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `sync_runtime._regenerate_workflow_pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

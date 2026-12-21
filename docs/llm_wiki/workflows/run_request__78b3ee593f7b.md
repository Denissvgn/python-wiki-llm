# run_request__78b3ee593f7b

**Entry point:** `sync_runtime.run_request`
**Modules involved:** [historical_release](../modules/historical_release.md), [host](../modules/host.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [maintenance_protocol](../modules/maintenance_protocol.md), [sync_guards](../modules/sync_guards.md), [sync_ownership](../modules/sync_ownership.md), [sync_runtime](../modules/sync_runtime.md), [wiki_git_delivery](../modules/wiki_git_delivery.md)

> Run one sync for a command: output goes to the host, stops raise SyncAborted.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `host.emit`
2. `knowledge_storage_lifecycle._outside_tree`
3. `host.emit`
4. `wiki_git_delivery.ownership_write_refusal`
5. `host.emit`
6. `sync_ownership.SyncOwnershipError`
7. `sync_guards.SyncGuardPlan`
8. `host.emit`
9. `maintenance_protocol.maintenance_write_operation`
10. `sync_guards.SyncGuardPlan`
11. `sync_guards.SyncGuard`
12. `historical_release.run_release`
13. `host.emit`
14. `host.emit`
15. `host.emit`
16. `host.emit`
17. `host.emit`
18. `knowledge_storage_lifecycle.finalize_knowledge_storage`
19. `host.emit`
20. `host.emit`
21. `host.emit`

## Touches

- [historical_release](../modules/historical_release.md)
- [host](../modules/host.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [sync_guards](../modules/sync_guards.md)
- [sync_ownership](../modules/sync_ownership.md)
- [sync_runtime](../modules/sync_runtime.md)
- [wiki_git_delivery](../modules/wiki_git_delivery.md)

## Behavior

This workflow starts at `sync_runtime.run_request`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

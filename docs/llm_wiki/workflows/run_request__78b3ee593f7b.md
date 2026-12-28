# run_request__78b3ee593f7b

**Entry point:** `sync_runtime.run_request`
**Modules involved:** [historical_release](../modules/historical_release.md), [host](../modules/host.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [maintenance_protocol](../modules/maintenance_protocol.md), [sync_guards](../modules/sync_guards.md), [sync_ownership](../modules/sync_ownership.md), [sync_runtime](../modules/sync_runtime.md), [wiki_commits](../modules/wiki_commits.md), [wiki_git_delivery](../modules/wiki_git_delivery.md)

> Run one sync for a command: output goes to the host, stops raise SyncAborted.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `host.emit`
2. `host.emit`
3. `knowledge_storage_lifecycle._outside_tree`
4. `host.emit`
5. `wiki_git_delivery.ownership_write_refusal`
6. `host.emit`
7. `sync_ownership.SyncOwnershipError`
8. `sync_guards.SyncGuardPlan`
9. `host.emit`
10. `wiki_commits.WikiCommits`
11. `wiki_commits.WikiCommits.open_conflicts`
12. `wiki_commits.WikiCommits.has_no_question`
13. `wiki_commits.WikiCommits.undo`
14. `host.emit`
15. `maintenance_protocol.maintenance_write_operation`
16. `sync_guards.SyncGuardPlan`
17. `sync_guards.SyncGuard`
18. `historical_release.run_release`
19. `host.emit`
20. `wiki_commits.WikiCommits.undo`
21. `host.emit`
22. `wiki_commits.drop_unneeded_objects`
23. `host.emit`
24. `host.emit`
25. `host.emit`
26. `host.emit`
27. `knowledge_storage_lifecycle.finalize_knowledge_storage`
28. `host.emit`
29. `host.emit`
30. `host.emit`

## Touches

- [historical_release](../modules/historical_release.md)
- [host](../modules/host.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [sync_guards](../modules/sync_guards.md)
- [sync_ownership](../modules/sync_ownership.md)
- [sync_runtime](../modules/sync_runtime.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_git_delivery](../modules/wiki_git_delivery.md)

## Behavior

This workflow starts at `sync_runtime.run_request`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

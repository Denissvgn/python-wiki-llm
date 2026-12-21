# check_sync_capacity

**Entry point:** `sync_recovery.check_sync_capacity`
**Modules involved:** [filesystem_guard](../modules/filesystem_guard.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [maintenance_protocol](../modules/maintenance_protocol.md), [maintenance_recovery](../modules/maintenance_recovery.md), [sync_recovery](../modules/sync_recovery.md), [validation](../modules/validation.md)

> Complete and independently reload the disposable tree before live publication.

Only the durable native plan enters this check. Optional analysis captures
have their own bounded, best-effort writer after a successful publication.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_io._absolute_path`
2. `knowledge_storage_io._absolute_path`
3. `maintenance_protocol.check_planned_recovery`
4. `knowledge_storage_io.read_guarded`
5. `filesystem_guard.atomic_write_guarded_bytes`
6. `validation.is_portable_relative_path`
7. `knowledge_storage_io._absolute_path`
8. `filesystem_guard.ensure_guarded_directory`
9. `filesystem_guard.atomic_write_guarded_bytes`
10. `maintenance_recovery._Destinations`
11. `maintenance_recovery._Destinations.check`
12. `maintenance_recovery._Destinations.check`
13. `maintenance_recovery.planned_recovery_bytes`
14. `maintenance_protocol._recovery_parent`
15. `knowledge_storage_lifecycle._committed_inputs`

## Touches

- [filesystem_guard](../modules/filesystem_guard.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_recovery](../modules/maintenance_recovery.md)
- [sync_recovery](../modules/sync_recovery.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `sync_recovery.check_sync_capacity`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

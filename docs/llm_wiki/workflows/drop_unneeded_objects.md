# drop_unneeded_objects

**Entry point:** `wiki_commits.drop_unneeded_objects`
**Modules involved:** [filesystem_guard](../modules/filesystem_guard.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [maintenance_protocol](../modules/maintenance_protocol.md), [wiki_commits](../modules/wiki_commits.md)

> Remove stored objects that came back for one sync and that the wiki does not need any more.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_io._absolute_path`
2. `maintenance_protocol.storage_writer_lock`
3. `knowledge_storage_lifecycle._committed_inputs`
4. `knowledge_storage_lifecycle.is_storage_path`
5. `filesystem_guard.unlink_guarded_bytes`

## Touches

- [filesystem_guard](../modules/filesystem_guard.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [wiki_commits](../modules/wiki_commits.md)

## Behavior

This workflow starts at `wiki_commits.drop_unneeded_objects`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

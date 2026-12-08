# save_recovery_catalog

**Entry point:** `maintenance_recovery.save_recovery_catalog`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [filesystem_guard](../modules/filesystem_guard.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [maintenance_recovery](../modules/maintenance_recovery.md)

> Publish complete file commitments after all exact immutable blobs exist.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_io._absolute_path`
2. `canonical_json.sha256_digest`
3. `filesystem_guard.ensure_guarded_directory`
4. `filesystem_guard.ensure_guarded_directory`
5. `knowledge_storage_io.read_guarded`
6. `filesystem_guard.unlink_guarded_bytes`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [maintenance_recovery](../modules/maintenance_recovery.md)

## Behavior

This workflow starts at `maintenance_recovery.save_recovery_catalog`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

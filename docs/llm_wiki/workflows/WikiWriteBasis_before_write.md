# WikiWriteBasis_before_write

**Entry point:** `maintenance_protocol.WikiWriteBasis.before_write`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [filesystem_guard](../modules/filesystem_guard.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [maintenance_protocol](../modules/maintenance_protocol.md), [maintenance_recovery](../modules/maintenance_recovery.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_io.read_guarded`
2. `knowledge_storage_io._absolute_path`
3. `canonical_json.sha256_digest`
4. `canonical_json.sha256_digest`
5. `knowledge_storage_io.read_guarded`
6. `knowledge_storage_io.read_guarded`
7. `maintenance_recovery.publication_journal`
8. `canonical_json.sha256_digest`
9. `filesystem_guard.atomic_write_guarded_bytes`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_recovery](../modules/maintenance_recovery.md)

## Behavior

This workflow starts at `maintenance_protocol.WikiWriteBasis.before_write`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# Capture_full

**Entry point:** `drift_lookups._Capture.full`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_lookups](../modules/drift_lookups.md), [knowledge_artifacts](../modules/knowledge_artifacts.md), [knowledge_envelope](../modules/knowledge_envelope.md), [knowledge_governance](../modules/knowledge_governance.md), [knowledge_storage](../modules/knowledge_storage.md), [maintenance_projection](../modules/maintenance_projection.md), [sync_manifest](../modules/sync_manifest.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_artifacts._decode_json_object`
2. `sync_manifest.SyncManifest.from_payload`
3. `knowledge_artifacts._decode_json_object`
4. `knowledge_artifacts.validate_knowledge_artifacts`
5. `knowledge_storage.KnowledgeStorageError`
6. `canonical_json.sha256_digest`
7. `knowledge_storage.canonical_bytes`
8. `knowledge_storage.KnowledgeStorageError`
9. `canonical_json.sha256_digest`
10. `knowledge_storage.KnowledgeStorageError`
11. `knowledge_governance.validate_governance_projection`
12. `knowledge_governance.parse_governance_ledger`
13. `knowledge_artifacts._decode_json_object`
14. `knowledge_envelope.hash_markdown_snapshot`
15. `knowledge_storage.KnowledgeStorageError`
16. `maintenance_projection.validate_maintenance_projection`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_lookups](../modules/drift_lookups.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [maintenance_projection](../modules/maintenance_projection.md)
- [sync_manifest](../modules/sync_manifest.md)

## Behavior

This workflow starts at `drift_lookups._Capture.full`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

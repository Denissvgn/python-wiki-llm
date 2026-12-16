# Capture_full

**Entry point:** `drift_lookups._Capture.full`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_lookups](../modules/drift_lookups.md), [knowledge_artifacts](../modules/knowledge_artifacts.md), [knowledge_envelope](../modules/knowledge_envelope.md), [knowledge_governance](../modules/knowledge_governance.md), [knowledge_packs](../modules/knowledge_packs.md), [knowledge_storage](../modules/knowledge_storage.md), [maintenance_projection](../modules/maintenance_projection.md), [sync_manifest](../modules/sync_manifest.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage.parse_store_root`
2. `knowledge_packs.parse_packed_root`
3. `knowledge_artifacts._decode_json_object`
4. `sync_manifest.SyncManifest.from_payload`
5. `knowledge_artifacts._decode_json_object`
6. `knowledge_artifacts.validate_knowledge_artifacts`
7. `knowledge_storage.KnowledgeStorageError`
8. `canonical_json.sha256_digest`
9. `knowledge_storage.canonical_bytes`
10. `knowledge_storage.KnowledgeStorageError`
11. `canonical_json.sha256_digest`
12. `knowledge_storage.KnowledgeStorageError`
13. `knowledge_governance.validate_governance_projection`
14. `knowledge_governance.parse_governance_ledger`
15. `knowledge_artifacts._decode_json_object`
16. `knowledge_envelope.hash_markdown_snapshot`
17. `knowledge_storage.KnowledgeStorageError`
18. `maintenance_projection.validate_maintenance_projection`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_lookups](../modules/drift_lookups.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_packs](../modules/knowledge_packs.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [maintenance_projection](../modules/maintenance_projection.md)
- [sync_manifest](../modules/sync_manifest.md)

## Behavior

This workflow starts at `drift_lookups._Capture.full`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

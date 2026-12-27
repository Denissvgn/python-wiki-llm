# owners

**Entry point:** `drift_sections._owners`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [documentation_queries](../modules/documentation_queries.md), [drift_lookups](../modules/drift_lookups.md), [drift_sections](../modules/drift_sections.md), [governed_names](../modules/governed_names.md), [knowledge_artifacts](../modules/knowledge_artifacts.md), [knowledge_governance](../modules/knowledge_governance.md), [knowledge_storage](../modules/knowledge_storage.md), [manifest_storage](../modules/manifest_storage.md), [sync_manifest](../modules/sync_manifest.md), [validation](../modules/validation.md)

> Bind the independent owner roster to the generation paged by the lookup.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `canonical_json.sha256_digest`
2. `knowledge_artifacts._decode_json_object`
3. `manifest_storage.ManifestStoreReader`
4. `sync_manifest.SyncManifest.from_payload`
5. `manifest_storage.ManifestStoreReader.materialize`
6. `sync_manifest.SyncManifest.from_payload`
7. `knowledge_storage.KnowledgeStorageError`
8. `drift_lookups.LookupSnapshot`
9. `canonical_json.sha256_digest`
10. `knowledge_storage.KnowledgeStorageError`
11. `knowledge_artifacts._decode_json_object`
12. `knowledge_artifacts.validate_surface_index_bytes`
13. `documentation_queries.surface_page_records`
14. `knowledge_governance.parse_governance_ledger`
15. `knowledge_artifacts._decode_json_object`
16. `governed_names.names_by_identity`
17. `drift_lookups.check_absent_authorities`
18. `validation.portable_path_key`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [documentation_queries](../modules/documentation_queries.md)
- [drift_lookups](../modules/drift_lookups.md)
- [drift_sections](../modules/drift_sections.md)
- [governed_names](../modules/governed_names.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [manifest_storage](../modules/manifest_storage.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `drift_sections._owners`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

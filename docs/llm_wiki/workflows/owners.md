# owners

**Entry point:** `drift_sections._owners`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [documentation_queries](../modules/documentation_queries.md), [drift_lookups](../modules/drift_lookups.md), [drift_sections](../modules/drift_sections.md), [knowledge_artifacts](../modules/knowledge_artifacts.md), [knowledge_governance](../modules/knowledge_governance.md), [knowledge_storage](../modules/knowledge_storage.md), [sync_manifest](../modules/sync_manifest.md), [validation](../modules/validation.md)

> Bind the independent owner roster to the generation paged by the lookup.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `canonical_json.sha256_digest`
2. `knowledge_artifacts._decode_json_object`
3. `sync_manifest.SyncManifest.from_payload`
4. `drift_lookups.LookupSnapshot`
5. `knowledge_storage.KnowledgeStorageError`
6. `knowledge_artifacts.validate_surface_index_bytes`
7. `documentation_queries.surface_page_records`
8. `knowledge_governance.parse_governance_ledger`
9. `knowledge_artifacts._decode_json_object`
10. `validation.portable_path_key`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [documentation_queries](../modules/documentation_queries.md)
- [drift_lookups](../modules/drift_lookups.md)
- [drift_sections](../modules/drift_sections.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `drift_sections._owners`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

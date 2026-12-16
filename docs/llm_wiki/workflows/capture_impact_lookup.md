# capture_impact_lookup

**Entry point:** `drift_lookups.capture_impact_lookup`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_lookups](../modules/drift_lookups.md), [knowledge_artifacts](../modules/knowledge_artifacts.md), [knowledge_storage](../modules/knowledge_storage.md)

> Read the source selectors and all attributed rows on one committed basis.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `canonical_json.sha256_digest`
2. `canonical_json.sha256_digest`
3. `canonical_json.sha256_digest`
4. `knowledge_artifacts._decode_json_object`
5. `knowledge_artifacts.validate_surface_index_bytes`
6. `knowledge_storage.KnowledgeStorageError`
7. `knowledge_storage.KnowledgeStorageError`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_lookups](../modules/drift_lookups.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_storage](../modules/knowledge_storage.md)

## Behavior

This workflow starts at `drift_lookups.capture_impact_lookup`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

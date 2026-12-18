# verify_bundle_commitments

**Entry point:** `knowledge_storage_access.verify_bundle_commitments`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [knowledge_envelope](../modules/knowledge_envelope.md), [knowledge_storage](../modules/knowledge_storage.md), [knowledge_storage_access](../modules/knowledge_storage_access.md)

> Bind the evaluated root to the surface, envelope and separate ledger.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `canonical_json.sha256_digest`
2. `knowledge_envelope.EvaluatedEnvelope`
3. `knowledge_storage.KnowledgeStorageError`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_access](../modules/knowledge_storage_access.md)

## Behavior

This workflow starts at `knowledge_storage_access.verify_bundle_commitments`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

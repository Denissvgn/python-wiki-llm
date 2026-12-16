# verify_markdown

**Entry point:** `drift_lookups._verify_markdown`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_lookups](../modules/drift_lookups.md), [io](../modules/io.md), [knowledge_storage](../modules/knowledge_storage.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `io.decode_markdown_bytes`
2. `canonical_json.sha256_digest`
3. `knowledge_storage.KnowledgeStorageError`
4. `knowledge_storage.KnowledgeStorageError`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_lookups](../modules/drift_lookups.md)
- [io](../modules/io.md)
- [knowledge_storage](../modules/knowledge_storage.md)

## Behavior

This workflow starts at `drift_lookups._verify_markdown`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# full_records

**Entry point:** `drift_lookups._full_records`
**Modules involved:** [documentation_queries](../modules/documentation_queries.md), [drift_lookups](../modules/drift_lookups.md), [knowledge_consumption](../modules/knowledge_consumption.md), [knowledge_loader](../modules/knowledge_loader.md), [knowledge_storage](../modules/knowledge_storage.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_consumption.build_knowledge_read_view`
2. `knowledge_loader.KnowledgeLoadResult`
3. `documentation_queries.DocumentationGraphQueryService`
4. `documentation_queries.compact_stored_knowledge_concept`
5. `knowledge_storage.KnowledgeStorageError`
6. `documentation_queries.DocumentationGraphQueryService._compact_knowledge_relationship`

## Touches

- [documentation_queries](../modules/documentation_queries.md)
- [drift_lookups](../modules/drift_lookups.md)
- [knowledge_consumption](../modules/knowledge_consumption.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [knowledge_storage](../modules/knowledge_storage.md)

## Behavior

This workflow starts at `drift_lookups._full_records`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# plan_generated_source_repairs

**Entry point:** `sync_generated_sections.plan_generated_source_repairs`
**Modules involved:** [described_pages](../modules/described_pages.md), [knowledge_evidence](../modules/knowledge_evidence.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [source_retirement](../modules/source_retirement.md), [sync_generated_sections](../modules/sync_generated_sections.md), [sync_ownership](../modules/sync_ownership.md), [sync_transitions](../modules/sync_transitions.md)

> Preflight all retained owners and semantic attribution before any write.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_retirement.retired_entity_semantics`
2. `knowledge_storage_io.StorageReadSession`
3. `knowledge_storage_io.StorageReadSession.read`
4. `knowledge_evidence.semantic_hash_for_file`
5. `described_pages.rows_of_all_sides`
6. `described_pages.recorded_rows`
7. `sync_transitions.RetainedPageRepair`
8. `sync_ownership.PageTransitionError`

## Touches

- [described_pages](../modules/described_pages.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_generated_sections](../modules/sync_generated_sections.md)
- [sync_ownership](../modules/sync_ownership.md)
- [sync_transitions](../modules/sync_transitions.md)

## Behavior

This workflow starts at `sync_generated_sections.plan_generated_source_repairs`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

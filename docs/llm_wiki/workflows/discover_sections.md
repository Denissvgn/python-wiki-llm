# discover_sections

**Entry point:** `drift_sections.discover_sections`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_lookups](../modules/drift_lookups.md), [drift_sections](../modules/drift_sections.md), [immutable](../modules/immutable.md), [knowledge_storage](../modules/knowledge_storage.md), [knowledge_storage_io](../modules/knowledge_storage_io.md)

> Read only the endpoint's repository-relative wiki. Selectors are source-relative.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `drift_lookups.LookupBudgetError`
3. `change_selection._safe_diff_path`
4. `drift_evidence.Collector`
5. `drift_facts.RuleFacts`
6. `drift_lookups.collect_drift_lookups`
7. `knowledge_storage.KnowledgeStorageError`
8. `knowledge_storage_io.StorageReadSession`
9. `knowledge_storage_io.StorageReadSession.recheck`
10. `knowledge_storage_io.StorageReadSession.recheck_work`
11. `drift_facts.RuleFacts`
12. `immutable.freeze`
13. `drift_lookups.LookupBudgetError`
14. `drift_lookups.lookup_gap`
15. `drift_facts.RuleFacts`
16. `immutable.freeze`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_lookups](../modules/drift_lookups.md)
- [drift_sections](../modules/drift_sections.md)
- [immutable](../modules/immutable.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)

## Behavior

This workflow starts at `drift_sections.discover_sections`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

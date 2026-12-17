# discover_sections

**Entry point:** `drift_sections.discover_sections`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_lookups](../modules/drift_lookups.md), [drift_section_budget](../modules/drift_section_budget.md), [drift_sections](../modules/drift_sections.md), [immutable](../modules/immutable.md), [knowledge_storage](../modules/knowledge_storage.md)

> Read only the endpoint's repository-relative wiki. Selectors are source-relative.

A caller may yield between source partitions, within the lifetime of the
open endpoint. Delivery page size never changes partition ownership.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `drift_lookups.LookupBudgetError`
3. `change_selection._safe_diff_path`
4. `drift_lookups.LookupBudgetError`
5. `knowledge_storage.KnowledgeStorageError`
6. `drift_lookups.check_absent_authorities`
7. `drift_section_budget.SectionBudget`
8. `drift_evidence.Collector`
9. `drift_facts.RuleFacts`
10. `immutable.freeze`
11. `drift_section_budget.SectionBudget`
12. `drift_facts.RuleFacts`
13. `immutable.freeze`
14. `drift_lookups.LookupBudgetError`
15. `drift_lookups.lookup_gap`
16. `drift_lookups.lookup_gap`
17. `drift_facts.RuleFacts`
18. `immutable.freeze`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_lookups](../modules/drift_lookups.md)
- [drift_section_budget](../modules/drift_section_budget.md)
- [drift_sections](../modules/drift_sections.md)
- [immutable](../modules/immutable.md)
- [knowledge_storage](../modules/knowledge_storage.md)

## Behavior

This workflow starts at `drift_sections.discover_sections`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

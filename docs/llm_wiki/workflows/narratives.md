# narratives

**Entry point:** `drift_ownership._narratives`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_ownership](../modules/drift_ownership.md), [knowledge_evidence](../modules/knowledge_evidence.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [publication_impact](../modules/publication_impact.md)

> Bind the entire watched source set and exact available content to its owner.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `knowledge_storage_io.StorageReadSession`
3. `change_selection._safe_diff_path`
4. `change_selection._safe_diff_path`
5. `knowledge_storage_io.StorageReadSession.read`
6. `publication_impact.publication_target_observation`
7. `knowledge_evidence.hash_json`
8. `drift_facts.RuleFacts`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_ownership](../modules/drift_ownership.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [publication_impact](../modules/publication_impact.md)

## Behavior

This workflow starts at `drift_ownership._narratives`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

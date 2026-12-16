# wiki_root

**Entry point:** `drift_sections._wiki_root`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_sections](../modules/drift_sections.md), [knowledge_storage](../modules/knowledge_storage.md), [source_selection](../modules/source_selection.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_selection.locate_exact_repository_path`
2. `change_selection._safe_diff_path`
3. `knowledge_storage.KnowledgeStorageError`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_sections](../modules/drift_sections.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [source_selection](../modules/source_selection.md)

## Behavior

This workflow starts at `drift_sections._wiki_root`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

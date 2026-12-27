# compute_sync_diff

**Entry point:** `sync_analysis.compute_sync_diff`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [knowledge_evidence](../modules/knowledge_evidence.md), [page_custody](../modules/page_custody.md), [sync_analysis](../modules/sync_analysis.md)

> Compare a managed manifest with one live structural inventory.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `page_custody.moved_classes`
2. `knowledge_evidence.hash_file`
3. `knowledge_evidence.semantic_hash_for_file`
4. `bootstrap_runtime.build_entity_page_map`
5. `bootstrap_runtime.build_module_page_map`
6. `bootstrap_runtime._module_name_from_path`
7. `bootstrap_runtime._page_name_for_module`
8. `bootstrap_runtime.build_entity_occurrence_page_map`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [page_custody](../modules/page_custody.md)
- [sync_analysis](../modules/sync_analysis.md)

## Behavior

This workflow starts at `sync_analysis.compute_sync_diff`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# check_handoff

**Entry point:** `wiki_git_delivery._check_handoff`
**Modules involved:** [knowledge_storage](../modules/knowledge_storage.md), [knowledge_storage_diagnostics](../modules/knowledge_storage_diagnostics.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [wiki_git_delivery](../modules/wiki_git_delivery.md), [wiki_git_policy](../modules/wiki_git_policy.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `wiki_git_policy._git_environment`
2. `knowledge_storage_diagnostics.inspect_git_range`
3. `knowledge_storage.KnowledgeStorageError`
4. `knowledge_storage.KnowledgeStorageError`
5. `knowledge_storage_io._absolute_path`

## Touches

- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_diagnostics](../modules/knowledge_storage_diagnostics.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [wiki_git_delivery](../modules/wiki_git_delivery.md)
- [wiki_git_policy](../modules/wiki_git_policy.md)

## Behavior

This workflow starts at `wiki_git_delivery._check_handoff`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

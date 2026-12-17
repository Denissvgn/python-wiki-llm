# workflow_link_updates

**Entry point:** `sync_runtime._workflow_link_updates`
**Modules involved:** [io](../modules/io.md), [knowledge_links](../modules/knowledge_links.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [module_retirement](../modules/module_retirement.md), [sync_runtime](../modules/sync_runtime.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Rewrite only parsed workflow destinations. Keep ambiguous references for review.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `wiki_surface.collect_wiki_pages`
2. `validation.portable_path_key`
3. `io.read_md`
4. `workflow_migration.rewrite_workflow_links`
5. `knowledge_storage_io.StorageReadSession`
6. `module_retirement.retained_documents`
7. `knowledge_links.iter_resolved_page_links`
8. `module_retirement.local_alias_resolver`
9. `validation.portable_path_key`
10. `knowledge_storage_io.StorageReadSession.recheck`

## Touches

- [io](../modules/io.md)
- [knowledge_links](../modules/knowledge_links.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [module_retirement](../modules/module_retirement.md)
- [sync_runtime](../modules/sync_runtime.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `sync_runtime._workflow_link_updates`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

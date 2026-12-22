# verify_changed_actions

**Entry point:** `drift_view_projection._verify_changed_actions`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_sections](../modules/drift_sections.md), [drift_view_projection](../modules/drift_view_projection.md), [infrastructure_sync](../modules/infrastructure_sync.md), [io](../modules/io.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [markdown_sections](../modules/markdown_sections.md), [source_selection](../modules/source_selection.md), [validation](../modules/validation.md)

> Reconstruct only existing GitHub Actions with proven unchanged custody.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `infrastructure_sync.build_infrastructure_sync_plan`
2. `validation.portable_path_key`
3. `drift_sections._wiki_root`
4. `knowledge_storage_io.StorageReadSession`
5. `infrastructure_sync.build_infrastructure_page_map`
6. `source_selection.locate_exact_repository_path`
7. `io.decode_markdown_bytes`
8. `knowledge_storage_io.StorageReadSession.read`
9. `bootstrap_runtime._generate_infrastructure_md`
10. `markdown_sections.normalize_markdown`
11. `markdown_sections.normalize_markdown`
12. `knowledge_storage_io.StorageReadSession.recheck`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_sections](../modules/drift_sections.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [io](../modules/io.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [source_selection](../modules/source_selection.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `drift_view_projection._verify_changed_actions`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

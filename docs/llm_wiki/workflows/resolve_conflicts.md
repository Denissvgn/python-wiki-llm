# resolve_conflicts

**Entry point:** `team.resolve_conflicts`
**Modules involved:** [extraction_service](../modules/extraction_service.md), [filesystem_guard](../modules/filesystem_guard.md), [io](../modules/io.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [merged_pages](../modules/merged_pages.md), [source_selection](../modules/source_selection.md), [source_snapshot](../modules/source_snapshot.md), [sync_manifest](../modules/sync_manifest.md), [team](../modules/team.md), [wiki_commits](../modules/wiki_commits.md), [wiki_merge](../modules/wiki_merge.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_selection.resolve_source_selection`
2. `wiki_commits.WikiCommits`
3. `wiki_merge.open_source_conflicts`
4. `sync_manifest.SyncManifest.load`
5. `io.read_md`
6. `wiki_commits.WikiCommits.manifest`
7. `source_selection.SourceSelectionError`
8. `source_selection.validate_persisted_source_selection_identity`
9. `source_snapshot.capture_source_selection_inputs`
10. `source_selection.validate_persisted_source_selection_identity`
11. `source_snapshot.build_source_snapshot`
12. `source_selection.validate_persisted_source_selection_identity`
13. `wiki_merge.state_to_keep`
14. `source_selection.validate_persisted_source_selection_identity`
15. `wiki_commits.lost_state_files`
16. `wiki_commits.WikiCommits.open_conflicts`
17. `wiki_merge.is_in_conflict`
18. `extraction_service.get_inventory_result`
19. `extraction_service.ExtractorFailureError`
20. `wiki_merge.ConflictResolver`
21. `merged_pages.Source`
22. `wiki_commits.WikiCommits.write`
23. `knowledge_storage_lifecycle.is_storage_path`
24. `io.decode_markdown_bytes`
25. `filesystem_guard.atomic_write_guarded_bytes`
26. `knowledge_storage_io._absolute_path`

## Touches

- [extraction_service](../modules/extraction_service.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [io](../modules/io.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [merged_pages](../modules/merged_pages.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [sync_manifest](../modules/sync_manifest.md)
- [team](../modules/team.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `team.resolve_conflicts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

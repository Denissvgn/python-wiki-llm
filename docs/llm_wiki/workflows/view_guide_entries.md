# view_guide_entries

**Entry point:** `drift_view_projection._view_guide_entries`
**Modules involved:** [drift_sections](../modules/drift_sections.md), [drift_view_projection](../modules/drift_view_projection.md), [io](../modules/io.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [source_selection](../modules/source_selection.md), [wiki_surface](../modules/wiki_surface.md)

> Only authored guide titles and names feed sync's generated guide list.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_sections._wiki_root`
2. `source_selection.locate_exact_repository_path`
3. `knowledge_storage_io.StorageReadSession`
4. `wiki_surface.canonical_path`
5. `io.decode_markdown_bytes`
6. `knowledge_storage_io.StorageReadSession.read`
7. `knowledge_storage_io.StorageReadSession.recheck`

## Touches

- [drift_sections](../modules/drift_sections.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [io](../modules/io.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [source_selection](../modules/source_selection.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_view_projection._view_guide_entries`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# committed_wiki

**Entry point:** `drift_content._committed_wiki`
**Modules involved:** [drift_content](../modules/drift_content.md), [drift_sections](../modules/drift_sections.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_sections._wiki_root`
2. `wiki_surface.collect_wiki_pages`
3. `knowledge_storage_io.StorageReadSession`
4. `drift_sections._owners`
5. `knowledge_storage_io.StorageReadSession.recheck`

## Touches

- [drift_content](../modules/drift_content.md)
- [drift_sections](../modules/drift_sections.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_content._committed_wiki`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

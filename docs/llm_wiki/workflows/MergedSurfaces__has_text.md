# MergedSurfaces__has_text

**Entry point:** `merged_surfaces.MergedSurfaces._has_text`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_surfaces](../modules/merged_surfaces.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Whether a file has a generated page on which somebody has written, or one that Git has not finished.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `described_pages.page_text`
2. `merge_conflicts.has_open_conflict`
3. `workflow_migration.has_neutral_generated_behavior`
4. `wiki_surface.PageKind`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `merged_surfaces.MergedSurfaces._has_text`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

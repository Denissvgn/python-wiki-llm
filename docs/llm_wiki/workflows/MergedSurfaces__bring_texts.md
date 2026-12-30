# MergedSurfaces__bring_texts

**Entry point:** `merged_surfaces.MergedSurfaces._bring_texts`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_surfaces](../modules/merged_surfaces.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Bring a text to the page of its function if another branch has changed it on a page with another name, and nobody has changed it here.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `wiki_surface.PageKind`
2. `described_pages.page_text`
3. `merge_conflicts.combine_section`
4. `merge_conflicts.Versions`
5. `described_pages.page_text`
6. `workflow_migration.has_neutral_generated_behavior`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `merged_surfaces.MergedSurfaces._bring_texts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

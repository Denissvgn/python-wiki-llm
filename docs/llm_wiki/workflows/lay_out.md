# lay_out

**Entry point:** `wiki_merge.lay_out`
**Modules involved:** [merged_pages](../modules/merged_pages.md), [merged_surfaces](../modules/merged_surfaces.md), [source_selection](../modules/source_selection.md), [wiki_merge](../modules/wiki_merge.md)

> Give the wiki what all branches of the unfinished merges have.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `merged_pages.Layout`
2. `merged_pages.Source`
3. `source_selection.resolve_source_selection`
4. `merged_pages.Sides`
5. `merged_pages.lay_out_pages`
6. `merged_surfaces.MergedSurfaces.find`
7. `merged_surfaces.MergedSurfaces`

## Touches

- [merged_pages](../modules/merged_pages.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [source_selection](../modules/source_selection.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge.lay_out`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

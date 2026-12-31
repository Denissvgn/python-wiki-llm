# ConflictResolver__combined

**Entry point:** `wiki_merge.ConflictResolver._combined`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_surfaces](../modules/merged_surfaces.md), [wiki_merge](../modules/wiki_merge.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `described_pages.page_scope`
2. `described_pages.described_declaration`
3. `merge_conflicts.combine_described`
4. `merged_surfaces.WorkflowWriters.others`
5. `merged_surfaces.WorkflowWriters`
6. `merge_conflicts.Versions`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge.ConflictResolver._combined`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

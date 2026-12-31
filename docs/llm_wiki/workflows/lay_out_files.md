# lay_out_files

**Entry point:** `wiki_merge._lay_out_files`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [merged_surfaces](../modules/merged_surfaces.md), [wiki_merge](../modules/wiki_merge.md)

> Find what the merge has dropped from the files that belong to no class or module.

Somebody can have taken a file, or all of them, from one side. A change that
only another side has made comes back, also to a file that somebody has
edited since then. The ``misplaced`` files get their own content back, and so
do those that they have now.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `merged_surfaces.WorkflowWriters`
2. `described_pages.page_text`
3. `merge_conflicts.has_text`
4. `described_pages.page_text`
5. `merged_pages.Dropped`
6. `described_pages.page_text`
7. `merge_conflicts.has_text`
8. `described_pages.page_text`
9. `merged_pages.Dropped`
10. `described_pages.page_text`
11. `described_pages.page_text`
12. `merged_pages.Dropped`
13. `described_pages.page_text`
14. `described_pages.page_text`
15. `merge_conflicts.has_text`
16. `described_pages.page_text`
17. `described_pages.page_text`
18. `described_pages.page_text`
19. `described_pages.page_text`
20. `described_pages.page_text`
21. `merged_pages.Dropped`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge._lay_out_files`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# lay_out_files

**Entry point:** `wiki_merge._lay_out_files`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [wiki_merge](../modules/wiki_merge.md)

> Find what the merge has dropped from the files that belong to no class or module.

Somebody can have taken a file, or all of them, from one side. A change that
only another side has made comes back, also to a file that somebody has
edited since then. The ``misplaced`` files get their own content back, and so
do those that they have now.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `described_pages.page_text`
2. `merge_conflicts.has_text`
3. `described_pages.page_text`
4. `merged_pages.Dropped`
5. `described_pages.page_text`
6. `merge_conflicts.has_text`
7. `described_pages.page_text`
8. `merged_pages.Dropped`
9. `described_pages.page_text`
10. `described_pages.page_text`
11. `merged_pages.Dropped`
12. `described_pages.page_text`
13. `described_pages.page_text`
14. `described_pages.page_text`
15. `described_pages.page_text`
16. `merged_pages.Dropped`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge._lay_out_files`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# merged_file

**Entry point:** `wiki_merge._merged_file`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [wiki_merge](../modules/wiki_merge.md)

> Combine all versions of a file, or bring those to an ``edited`` one that have not reached it yet.

Leave out the sides ``without`` a text for it. At the end, the sync names what they have written.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `merge_conflicts.Losses`
2. `merge_conflicts.Losses`
3. `described_pages.page_text`
4. `merge_conflicts.Versions`
5. `merge_conflicts.combine_whole`
6. `merged_pages.Dropped`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge._merged_file`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

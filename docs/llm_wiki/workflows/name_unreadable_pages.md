# name_unreadable_pages

**Entry point:** `wiki_merge._name_unreadable_pages`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [wiki_merge](../modules/wiki_merge.md)

> Name the pages of a branch whose index nobody can read, for example because it comes from a later version of this program.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `described_pages.page_text`
2. `described_pages.page_text`
3. `described_pages.page_text`
4. `merge_conflicts.own_texts`
5. `described_pages.page_scope`
6. `merge_conflicts.own_texts`
7. `described_pages.page_scope`
8. `merge_conflicts.has_text`
9. `merged_pages.Dropped`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge._name_unreadable_pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

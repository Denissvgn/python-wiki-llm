# name_lost_edits

**Entry point:** `wiki_merge._name_lost_edits`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [wiki_merge](../modules/wiki_merge.md)

> Name what somebody has written after a merge, if a later one has dropped it, or somebody has taken the wiki of a branch then.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `merge_conflicts.known_texts`
2. `merge_conflicts.has_text`
3. `described_pages.page_text`
4. `merged_pages.Dropped`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge._name_lost_edits`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

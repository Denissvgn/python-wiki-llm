# Sides_is_edited

**Entry point:** `merged_pages.Sides.is_edited`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [wiki_commits](../modules/wiki_commits.md)

> Whether a person has changed a file since the merge, beyond the choice between the sides.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `wiki_commits.is_same_text`
2. `merge_conflicts.has_own_line`
3. `described_pages.page_text`
4. `described_pages.page_text`
5. `described_pages.page_text`
6. `described_pages.page_declaration`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [wiki_commits](../modules/wiki_commits.md)

## Behavior

This workflow starts at `merged_pages.Sides.is_edited`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

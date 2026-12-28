# Page_is_merged

**Entry point:** `merged_pages.Page.is_merged`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [wiki_commits](../modules/wiki_commits.md)

> Whether a file has the changes of all sides, and nothing of another page.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `merge_conflicts.has_open_conflict`
2. `described_pages.page_text`
3. `wiki_commits.is_same_text`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [wiki_commits](../modules/wiki_commits.md)

## Behavior

This workflow starts at `merged_pages.Page.is_merged`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

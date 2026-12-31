# take_surfaces

**Entry point:** `wiki_merge._take_surfaces`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [merged_surfaces](../modules/merged_surfaces.md), [wiki_merge](../modules/wiki_merge.md)

> Give workflow and flow pages their right content if somebody has taken them from another name.

If one branch renames a function and the other one writes about it, Git
compares their pages. The version of the second branch still describes the
code under its old name. So only the text of a person stays from it. Return
these pages, and those where Git has put a page that a person has created,
each with the name of that page.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `described_pages.page_text`
2. `described_pages.page_text`
3. `merged_surfaces.WorkflowWriters.others`
4. `merged_surfaces.WorkflowWriters`
5. `merge_conflicts.combine_section`
6. `merge_conflicts.Versions`
7. `merge_conflicts.has_text`
8. `described_pages.page_text`
9. `merged_pages.Dropped`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `wiki_merge._take_surfaces`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# Placement__find_leftovers

**Entry point:** `merged_pages._Placement._find_leftovers`
**Modules involved:** [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [merged_pages](../modules/merged_pages.md), [validation](../modules/validation.md)

> Find the pages that Git has left under a name that no branch has now, for example between two picked commits.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `validation.portable_path_key`
3. `described_pages.page_declaration`
4. `merge_conflicts.has_open_conflict`
5. `described_pages.page_text`

## Touches

- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [merged_pages](../modules/merged_pages.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `merged_pages._Placement._find_leftovers`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

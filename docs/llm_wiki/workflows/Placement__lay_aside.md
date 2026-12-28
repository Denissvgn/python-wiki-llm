# Placement__lay_aside

**Entry point:** `merged_pages._Placement._lay_aside`
**Modules involved:** [described_pages](../modules/described_pages.md), [merged_pages](../modules/merged_pages.md), [validation](../modules/validation.md), [wiki_commits](../modules/wiki_commits.md)

> Find a place for the versions that are not in the wiki, as far as somebody needs them.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `validation.portable_path_key`
3. `wiki_commits.is_same_text`
4. `described_pages.page_declaration`
5. `described_pages.page_text`
6. `validation.portable_path_key`
7. `validation.portable_path_key`
8. `validation.portable_path_key`
9. `validation.portable_path_key`
10. `validation.portable_path_key`

## Touches

- [described_pages](../modules/described_pages.md)
- [merged_pages](../modules/merged_pages.md)
- [validation](../modules/validation.md)
- [wiki_commits](../modules/wiki_commits.md)

## Behavior

This workflow starts at `merged_pages._Placement._lay_aside`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

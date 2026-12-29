# with_unrecorded_pages

**Entry point:** `unrecorded_pages.with_unrecorded_pages`
**Modules involved:** [page_custody](../modules/page_custody.md), [sync_transitions](../modules/sync_transitions.md), [unrecorded_pages](../modules/unrecorded_pages.md), [validation](../modules/validation.md)

> Return the manifest with the pages that merged branches have brought.

``layout`` tells which page of which commit a file has after a merge. It
gets the texts that somebody has decided against, and the pages that have
to stay next to another one. ``trace`` follows the recorded declarations of
a manifest into the current source, and ``generate`` returns the page of a
current one. ``artifacts`` are those of the last sync. ``leaving`` are the
keys of pages that go anyway.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `validation.portable_path_key`
3. `sync_transitions._inspected_pages`
4. `sync_transitions._prior_ownership`
5. `page_custody.MergedPages`

## Touches

- [page_custody](../modules/page_custody.md)
- [sync_transitions](../modules/sync_transitions.md)
- [unrecorded_pages](../modules/unrecorded_pages.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `unrecorded_pages.with_unrecorded_pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

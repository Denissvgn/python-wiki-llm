# with_merged_pages

**Entry point:** `sync_runtime._with_merged_pages`
**Modules involved:** [host](../modules/host.md), [maintenance_evidence](../modules/maintenance_evidence.md), [page_custody](../modules/page_custody.md), [sync_runtime](../modules/sync_runtime.md), [sync_transitions](../modules/sync_transitions.md), [unrecorded_pages](../modules/unrecorded_pages.md)

> Know the pages that a merged branch has brought. This sync removes the ``leaving`` ones.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `host.emit`
2. `sync_transitions.current_page_keys`
3. `unrecorded_pages.with_unrecorded_pages`
4. `maintenance_evidence.current_acknowledgments`
5. `maintenance_evidence.current_acknowledgments`
6. `page_custody.MergedPages`

## Touches

- [host](../modules/host.md)
- [maintenance_evidence](../modules/maintenance_evidence.md)
- [page_custody](../modules/page_custody.md)
- [sync_runtime](../modules/sync_runtime.md)
- [sync_transitions](../modules/sync_transitions.md)
- [unrecorded_pages](../modules/unrecorded_pages.md)

## Behavior

This workflow starts at `sync_runtime._with_merged_pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

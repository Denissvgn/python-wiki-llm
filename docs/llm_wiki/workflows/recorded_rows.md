# recorded_rows

**Entry point:** `drift_content._recorded_rows`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_comparison](../modules/drift_comparison.md), [drift_content](../modules/drift_content.md), [source_retirement](../modules/source_retirement.md), [sync_manifest](../modules/sync_manifest.md)

> Return the descriptions that earlier syncs generated for one source page.

The record can only show that nobody wrote a text by hand. A stale row
remains a difference in either case. It holds the text as it stands in the
source, and a page can show it without its links.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_retirement.historical_entity_semantics`
2. `sync_manifest.ManifestPageSource`
3. `drift_comparison.described_row`
4. `bootstrap_runtime._source_doc_first_line`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_comparison](../modules/drift_comparison.md)
- [drift_content](../modules/drift_content.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_manifest](../modules/sync_manifest.md)

## Behavior

This workflow starts at `drift_content._recorded_rows`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

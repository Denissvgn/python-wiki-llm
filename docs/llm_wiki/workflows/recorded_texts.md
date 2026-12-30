# recorded_texts

**Entry point:** `drift_content._recorded_texts`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [described_pages](../modules/described_pages.md), [drift_comparison](../modules/drift_comparison.md), [drift_content](../modules/drift_content.md), [source_retirement](../modules/source_retirement.md), [sync_manifest](../modules/sync_manifest.md)

> Return what earlier syncs wrote on one source page: its table rows and docstrings.

The record can only show that nobody wrote a text by hand. A stale row
remains a difference in either case. The last value is the record that the
next sync of the page uses.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_retirement.historical_entity_semantics`
2. `sync_manifest.ManifestPageSource`
3. `drift_comparison.described_row`
4. `described_pages.repeated_rows`
5. `bootstrap_runtime.shown_semantics`
6. `drift_comparison.described_row`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [described_pages](../modules/described_pages.md)
- [drift_comparison](../modules/drift_comparison.md)
- [drift_content](../modules/drift_content.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_manifest](../modules/sync_manifest.md)

## Behavior

This workflow starts at `drift_content._recorded_texts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

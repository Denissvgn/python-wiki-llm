# join

**Entry point:** `drift_sections._join`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_sections](../modules/drift_sections.md), [io](../modules/io.md), [section_ownership](../modules/section_ownership.md), [sync_analysis](../modules/sync_analysis.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_analysis._recorded_entity_pages`
2. `io.decode_markdown_bytes`
3. `section_ownership.observe_page_sections`
4. `canonical_json.compact_bytes`
5. `canonical_json.compact_bytes`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_sections](../modules/drift_sections.md)
- [io](../modules/io.md)
- [section_ownership](../modules/section_ownership.md)
- [sync_analysis](../modules/sync_analysis.md)

## Behavior

This workflow starts at `drift_sections._join`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

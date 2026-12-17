# join

**Entry point:** `drift_sections._join`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_sections](../modules/drift_sections.md), [io](../modules/io.md), [section_ownership](../modules/section_ownership.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `io.decode_markdown_bytes`
2. `section_ownership.observe_page_sections`
3. `canonical_json.compact_bytes`
4. `canonical_json.compact_bytes`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_sections](../modules/drift_sections.md)
- [io](../modules/io.md)
- [section_ownership](../modules/section_ownership.md)

## Behavior

This workflow starts at `drift_sections._join`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

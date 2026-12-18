# comparison_page

**Entry point:** `drift_comparison._comparison_page`
**Modules involved:** [drift_comparison](../modules/drift_comparison.md), [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md), [wiki_media](../modules/wiki_media.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `markdown_sections.parse_markdown_document`
2. `wiki_media.mask_markdown_code`
3. `section_ownership.classify_section_ownership`
4. `section_ownership.classify_section_ownership`

## Touches

- [drift_comparison](../modules/drift_comparison.md)
- [markdown_sections](../modules/markdown_sections.md)
- [section_ownership](../modules/section_ownership.md)
- [wiki_media](../modules/wiki_media.md)

## Behavior

This workflow starts at `drift_comparison._comparison_page`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

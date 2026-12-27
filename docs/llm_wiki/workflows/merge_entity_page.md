# merge_entity_page

**Entry point:** `sync_runtime._merge_entity_page`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md), [sync_runtime](../modules/sync_runtime.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `section_ownership.SemanticMergeResult`
2. `markdown_sections.parse_markdown_document`
3. `markdown_sections.parse_markdown_document`
4. `bootstrap_runtime.shown_docstring`
5. `markdown_sections.description_parts`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [markdown_sections](../modules/markdown_sections.md)
- [section_ownership](../modules/section_ownership.md)
- [sync_runtime](../modules/sync_runtime.md)

## Behavior

This workflow starts at `sync_runtime._merge_entity_page`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

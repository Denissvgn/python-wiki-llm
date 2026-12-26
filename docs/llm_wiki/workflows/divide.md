# divide

**Entry point:** `sync_generated_sections._divide`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md), [sync_generated_sections](../modules/sync_generated_sections.md)

> Return a page up to its generated sections, and the rest of both pages.

The Description can contain the headings of generated sections, so repair
only what follows it, and the lines above it. A code block without an end
hides these sections. An earlier version could cause that, and then added
them again and again.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `bootstrap_runtime.shown_docstring`
2. `markdown_sections.describe_new_page`
3. `markdown_sections.normalize_markdown`
4. `markdown_sections.describe_page`
5. `markdown_sections.normalize_markdown`
6. `section_ownership.repair_source_page_header`
7. `markdown_sections.close_open_block`
8. `markdown_sections.uncover_sections`
9. `markdown_sections.is_generated_section`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [markdown_sections](../modules/markdown_sections.md)
- [section_ownership](../modules/section_ownership.md)
- [sync_generated_sections](../modules/sync_generated_sections.md)

## Behavior

This workflow starts at `sync_generated_sections._divide`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

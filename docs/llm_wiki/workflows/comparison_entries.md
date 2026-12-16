# comparison_entries

**Entry point:** `drift_comparison._comparison_entries`
**Modules involved:** [drift_comparison](../modules/drift_comparison.md), [knowledge_evidence](../modules/knowledge_evidence.md), [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md), [wiki_media](../modules/wiki_media.md)

> Bind each row to its column names and the source heading's cell policy.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `wiki_media.mask_fenced_code_blocks`
2. `section_ownership.classify_section_ownership`
3. `knowledge_evidence.hash_json`
4. `markdown_sections.is_table_separator`
5. `markdown_sections.split_table_row`
6. `markdown_sections.split_table_row`
7. `knowledge_evidence.hash_json`
8. `markdown_sections.split_table_row`
9. `markdown_sections.is_placeholder_description`
10. `knowledge_evidence.hash_json`
11. `knowledge_evidence.hash_json`

## Touches

- [drift_comparison](../modules/drift_comparison.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [markdown_sections](../modules/markdown_sections.md)
- [section_ownership](../modules/section_ownership.md)
- [wiki_media](../modules/wiki_media.md)

## Behavior

This workflow starts at `drift_comparison._comparison_entries`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

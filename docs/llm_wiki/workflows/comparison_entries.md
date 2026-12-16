# comparison_entries

**Entry point:** `drift_comparison._comparison_entries`
**Modules involved:** [drift_comparison](../modules/drift_comparison.md), [knowledge_evidence](../modules/knowledge_evidence.md), [markdown_sections](../modules/markdown_sections.md), [section_ownership](../modules/section_ownership.md)

> Bind each row to its column names and the source heading's cell policy.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `section_ownership.classify_section_ownership`
2. `knowledge_evidence.hash_json`
3. `markdown_sections.is_placeholder_description`
4. `knowledge_evidence.hash_json`
5. `knowledge_evidence.hash_json`

## Touches

- [drift_comparison](../modules/drift_comparison.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [markdown_sections](../modules/markdown_sections.md)
- [section_ownership](../modules/section_ownership.md)

## Behavior

This workflow starts at `drift_comparison._comparison_entries`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# Search_pages

**Entry point:** `unrecorded_pages._Search.pages`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [described_pages](../modules/described_pages.md), [io](../modules/io.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [markdown_sections](../modules/markdown_sections.md), [unrecorded_pages](../modules/unrecorded_pages.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_io.StorageReadSession`
2. `canonical_json.sha256_digest`
3. `markdown_sections.normalize_markdown`
4. `io.decode_markdown_bytes`
5. `described_pages.described_declaration`
6. `described_pages.page_scope`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [described_pages](../modules/described_pages.md)
- [io](../modules/io.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [unrecorded_pages](../modules/unrecorded_pages.md)

## Behavior

This workflow starts at `unrecorded_pages._Search.pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# Search_other_texts

**Entry point:** `unrecorded_pages._Search.other_texts`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [described_pages](../modules/described_pages.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [source_retirement](../modules/source_retirement.md), [unrecorded_pages](../modules/unrecorded_pages.md), [validation](../modules/validation.md)

> Collect what any side of a merge has generated for each page or its class, also for each row of its tables.

Return the files of those whose page has changed since our last sync as
well. It can show such a text now, even if the file is the same.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_retirement.retired_entity_semantics`
2. `described_pages.recorded_texts`
3. `described_pages.recorded_rows`
4. `knowledge_storage_io.StorageReadSession`
5. `validation.portable_path_key`
6. `canonical_json.sha256_digest`
7. `described_pages.page_text`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [described_pages](../modules/described_pages.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [source_retirement](../modules/source_retirement.md)
- [unrecorded_pages](../modules/unrecorded_pages.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `unrecorded_pages._Search.other_texts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

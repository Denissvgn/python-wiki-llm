# inspect_content

**Entry point:** `drift_content._inspect_content`
**Modules involved:** [drift_comparison](../modules/drift_comparison.md), [drift_content](../modules/drift_content.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [io](../modules/io.md), [knowledge_storage_io](../modules/knowledge_storage_io.md)

> Bound the read and its mandatory recheck together, separately per endpoint.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `knowledge_storage_io.StorageReadSession`
3. `knowledge_storage_io.StorageReadSession.read`
4. `io.decode_markdown_bytes`
5. `drift_comparison.compare_page`
6. `drift_comparison.SectionDifference`
7. `drift_comparison.compare_page`
8. `knowledge_storage_io.StorageReadSession.recheck`
9. `drift_facts.RuleFacts`

## Touches

- [drift_comparison](../modules/drift_comparison.md)
- [drift_content](../modules/drift_content.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [io](../modules/io.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)

## Behavior

This workflow starts at `drift_content._inspect_content`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# inspect_content

**Entry point:** `drift_content._inspect_content`
**Modules involved:** [drift_comparison](../modules/drift_comparison.md), [drift_content](../modules/drift_content.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [knowledge_evidence](../modules/knowledge_evidence.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [sync_manifest](../modules/sync_manifest.md)

> Bound the read and its mandatory recheck together, separately per endpoint.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `sync_manifest.ManifestPageSource`
3. `knowledge_storage_io.StorageReadSession`
4. `knowledge_evidence.hash_json`
5. `drift_comparison.compare_page`
6. `drift_comparison.SectionDifference`
7. `drift_comparison.described_rows`
8. `drift_comparison.compare_page`
9. `drift_comparison.Docstrings`
10. `knowledge_storage_io.StorageReadSession.recheck`
11. `drift_facts.RuleFacts`

## Touches

- [drift_comparison](../modules/drift_comparison.md)
- [drift_content](../modules/drift_content.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [sync_manifest](../modules/sync_manifest.md)

## Behavior

This workflow starts at `drift_content._inspect_content`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

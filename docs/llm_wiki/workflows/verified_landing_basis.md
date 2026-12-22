# verified_landing_basis

**Entry point:** `sync_range._verified_landing_basis`
**Modules involved:** [analysis_compatibility](../modules/analysis_compatibility.md), [knowledge_evidence](../modules/knowledge_evidence.md), [knowledge_orchestration](../modules/knowledge_orchestration.md), [knowledge_reuse](../modules/knowledge_reuse.md), [sync_manifest](../modules/sync_manifest.md), [sync_range](../modules/sync_range.md), [sync_runtime](../modules/sync_runtime.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_manifest.SyncManifest.load`
2. `knowledge_orchestration.capture_committed_knowledge`
3. `sync_runtime._manifest_openapi_path`
4. `knowledge_evidence.hash_file`
5. `knowledge_reuse.wiki_input_hashes`
6. `knowledge_evidence.hash_json`
7. `knowledge_orchestration.runtime_source_snapshot_hash`
8. `analysis_compatibility.producer_contracts`
9. `knowledge_reuse.implementation_hash`

## Touches

- [analysis_compatibility](../modules/analysis_compatibility.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_reuse](../modules/knowledge_reuse.md)
- [sync_manifest](../modules/sync_manifest.md)
- [sync_range](../modules/sync_range.md)
- [sync_runtime](../modules/sync_runtime.md)

## Behavior

This workflow starts at `sync_range._verified_landing_basis`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

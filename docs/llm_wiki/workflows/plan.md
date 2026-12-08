# plan

**Entry point:** `module_retirement.plan`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [historical_sources](../modules/historical_sources.md), [host](../modules/host.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [module_retirement](../modules/module_retirement.md), [source_snapshot](../modules/source_snapshot.md), [validation](../modules/validation.md)

> Select exact preimages before sync can change either pages or source mappings.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `validation.portable_path_key`
3. `historical_sources.read_records`
4. `historical_sources.latest_released_pages`
5. `validation.portable_path_key`
6. `validation.portable_path_key`
7. `validation.portable_path_key`
8. `source_snapshot.confirmed_missing_source_paths`
9. `knowledge_storage_io.StorageReadSession`
10. `host.emit`
11. `canonical_json.sha256_digest`
12. `host.emit`
13. `canonical_json.sha256_digest`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [historical_sources](../modules/historical_sources.md)
- [host](../modules/host.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [module_retirement](../modules/module_retirement.md)
- [source_snapshot](../modules/source_snapshot.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `module_retirement.plan`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

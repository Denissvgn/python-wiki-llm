# retire

**Entry point:** `module_retirement.retire`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [filesystem_guard](../modules/filesystem_guard.md), [host](../modules/host.md), [knowledge_links](../modules/knowledge_links.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [module_retirement](../modules/module_retirement.md), [source_retirement](../modules/source_retirement.md), [validation](../modules/validation.md)

> Check links in the final projected pages, then unlink against the planned bytes.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `knowledge_storage_io.StorageReadSession`
3. `knowledge_links.iter_retained_page_links`
4. `knowledge_storage_io.StorageReadSession`
5. `canonical_json.sha256_digest`
6. `source_retirement.SourceRetirementError`
7. `filesystem_guard.unlink_guarded_bytes`
8. `host.emit`
9. `host.emit`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [filesystem_guard](../modules/filesystem_guard.md)
- [host](../modules/host.md)
- [knowledge_links](../modules/knowledge_links.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [module_retirement](../modules/module_retirement.md)
- [source_retirement](../modules/source_retirement.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `module_retirement.retire`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

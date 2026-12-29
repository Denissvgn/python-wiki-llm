# retained_pages

**Entry point:** `page_custody._retained_pages`
**Modules involved:** [page_custody](../modules/page_custody.md), [source_retirement](../modules/source_retirement.md), [sync_manifest](../modules/sync_manifest.md), [validation](../modules/validation.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `validation.portable_path_key`
3. `source_retirement.SourceRetirementError`
4. `validation.portable_path_key`
5. `validation.portable_path_key`
6. `validation.portable_path_key`
7. `validation.portable_path_key`
8. `validation.portable_path_key`
9. `validation.portable_path_key`
10. `validation.portable_path_key`
11. `validation.portable_path_key`
12. `validation.portable_path_key`
13. `validation.portable_path_key`
14. `validation.portable_path_key`
15. `validation.portable_path_key`
16. `sync_manifest.ManifestPageSource`
17. `validation.portable_path_key`
18. `sync_manifest.ManifestPageSource`
19. `validation.portable_path_key`
20. `validation.portable_path_key`

## Touches

- [page_custody](../modules/page_custody.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `page_custody._retained_pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

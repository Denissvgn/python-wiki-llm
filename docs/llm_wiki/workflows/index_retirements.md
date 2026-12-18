# index_retirements

**Entry point:** `drift_view_projection._index_retirements`
**Modules involved:** [drift_view_projection](../modules/drift_view_projection.md), [source_retirement](../modules/source_retirement.md), [sync_analysis](../modules/sync_analysis.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_retirement.discover_retired_entities`
2. `sync_analysis.compute_sync_diff`
3. `validation.portable_path_key`
4. `wiki_surface.canonical_path`
5. `validation.portable_path_key`

## Touches

- [drift_view_projection](../modules/drift_view_projection.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_analysis](../modules/sync_analysis.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_view_projection._index_retirements`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

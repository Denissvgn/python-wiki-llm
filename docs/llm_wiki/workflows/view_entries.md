# view_entries

**Entry point:** `drift_view_projection._view_entries`
**Modules involved:** [api_contracts](../modules/api_contracts.md), [drift_evidence](../modules/drift_evidence.md), [drift_reachability](../modules/drift_reachability.md), [drift_view_projection](../modules/drift_view_projection.md), [entrypoints](../modules/entrypoints.md), [paths](../modules/paths.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `entrypoints.read_console_scripts`
2. `drift_reachability._scripts`
3. `drift_evidence.Collector`
4. `entrypoints.get_detailed_entry_points`
5. `drift_evidence.Collector`
6. `drift_evidence.discovery_evidence`
7. `api_contracts.attach_routes_to_entry_points`
8. `entrypoints.entry_points_from_detailed_observations`
9. `wiki_surface.canonical_path`
10. `validation.portable_path_key`
11. `paths.is_test_source_path`

## Touches

- [api_contracts](../modules/api_contracts.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_reachability](../modules/drift_reachability.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [entrypoints](../modules/entrypoints.md)
- [paths](../modules/paths.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_view_projection._view_entries`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

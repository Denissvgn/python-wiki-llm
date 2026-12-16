# view_workflows

**Entry point:** `drift_view_projection._view_workflows`
**Modules involved:** [drift_view_projection](../modules/drift_view_projection.md), [drift_views](../modules/drift_views.md), [extraction_service](../modules/extraction_service.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_views._workflows`
2. `extraction_service.get_call_graph`
3. `validation.portable_path_key`
4. `wiki_surface.canonical_path`
5. `wiki_surface.canonical_path`

## Touches

- [drift_view_projection](../modules/drift_view_projection.md)
- [drift_views](../modules/drift_views.md)
- [extraction_service](../modules/extraction_service.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_view_projection._view_workflows`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# view_flow_pages

**Entry point:** `drift_view_projection._view_flow_pages`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [data_flow](../modules/data_flow.md), [drift_reachability](../modules/drift_reachability.md), [drift_traversal](../modules/drift_traversal.md), [drift_view_projection](../modules/drift_view_projection.md), [entrypoints](../modules/entrypoints.md), [extraction_service](../modules/extraction_service.md)

> Share one graph across the affected entries without limiting the input roster.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `extraction_service.resolve_call_edges`
2. `drift_reachability._declarations`
3. `entrypoints.build_flow_context`
4. `data_flow.build_data_flow_context`
5. `drift_traversal.build_flow_verifier`
6. `entrypoints.build_flow`
7. `data_flow.analyze_data_flow`
8. `bootstrap_runtime._generate_flow_md`
9. `bootstrap_runtime._api_operations_for_entry_point`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [data_flow](../modules/data_flow.md)
- [drift_reachability](../modules/drift_reachability.md)
- [drift_traversal](../modules/drift_traversal.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [entrypoints](../modules/entrypoints.md)
- [extraction_service](../modules/extraction_service.md)

## Behavior

This workflow starts at `drift_view_projection._view_flow_pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

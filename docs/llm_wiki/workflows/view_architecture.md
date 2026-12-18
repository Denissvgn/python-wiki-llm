# view_architecture

**Entry point:** `drift_view_projection._view_architecture`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_view_projection](../modules/drift_view_projection.md), [paths](../modules/paths.md), [services_dependencies](../modules/services_dependencies.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `paths.is_test_source_path`
2. `services_dependencies.analyze_dependencies`
3. `wiki_surface.canonical_path`
4. `bootstrap_runtime._generate_dependencies_md`
5. `bootstrap_runtime._generate_load_order_md`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [paths](../modules/paths.md)
- [services_dependencies](../modules/services_dependencies.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_view_projection._view_architecture`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

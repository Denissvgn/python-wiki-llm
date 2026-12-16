# render_sources

**Entry point:** `drift_projection._render_sources`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_projection](../modules/drift_projection.md), [extraction_service](../modules/extraction_service.md), [module_maps](../modules/module_maps.md), [services_dependencies](../modules/services_dependencies.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `bootstrap_runtime._prepare_bootstrap_page_maps`
2. `validation.portable_path_key`
3. `wiki_surface.canonical_path`
4. `services_dependencies.analyze_dependencies`
5. `module_maps.build_module_dependency_maps`
6. `bootstrap_runtime._build_relationships`
7. `bootstrap_runtime._build_entity_relationship_summary_map`
8. `extraction_service.resolve_call_edges`
9. `bootstrap_runtime._file_entity_page_map_from_occurrences`
10. `bootstrap_runtime._generate_module_md`
11. `bootstrap_runtime._generate_entity_md`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_projection](../modules/drift_projection.md)
- [extraction_service](../modules/extraction_service.md)
- [module_maps](../modules/module_maps.md)
- [services_dependencies](../modules/services_dependencies.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_projection._render_sources`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# view_infrastructure_entries

**Entry point:** `drift_view_projection._view_infrastructure_entries`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_comparison](../modules/drift_comparison.md), [drift_sections](../modules/drift_sections.md), [drift_view_projection](../modules/drift_view_projection.md), [drift_views](../modules/drift_views.md), [extraction_service](../modules/extraction_service.md), [infrastructure_inventory](../modules/infrastructure_inventory.md), [infrastructure_sync](../modules/infrastructure_sync.md), [section_ownership](../modules/section_ownership.md), [source_selection](../modules/source_selection.md), [source_snapshot](../modules/source_snapshot.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

> Derive new destinations from source even before the first page exists.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_sections._wiki_root`
2. `source_selection.locate_exact_repository_path`
3. `extraction_service.get_docker_inventory`
4. `infrastructure_inventory.get_yaml_infrastructure_inventory`
5. `infrastructure_sync.build_infrastructure_sync_plan`
6. `validation.portable_path_key`
7. `source_snapshot.unsupported_source_summary`
8. `wiki_surface.canonical_path`
9. `wiki_surface.mcp_uri`
10. `bootstrap_runtime._generate_infrastructure_md`
11. `section_ownership.observe_page_sections`
12. `drift_comparison.infrastructure_adapter_headings`
13. `infrastructure_inventory.infrastructure_display_label`
14. `drift_views.ViewPage`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_comparison](../modules/drift_comparison.md)
- [drift_sections](../modules/drift_sections.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [drift_views](../modules/drift_views.md)
- [extraction_service](../modules/extraction_service.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [section_ownership](../modules/section_ownership.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_view_projection._view_infrastructure_entries`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# view_infrastructure_entries

**Entry point:** `drift_view_projection._view_infrastructure_entries`
**Modules involved:** [drift_sections](../modules/drift_sections.md), [drift_view_projection](../modules/drift_view_projection.md), [extraction_service](../modules/extraction_service.md), [infrastructure_inventory](../modules/infrastructure_inventory.md), [infrastructure_sync](../modules/infrastructure_sync.md), [source_selection](../modules/source_selection.md)

> Rebuild links only for the unchanged, fully recorded infrastructure roster.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_sections._wiki_root`
2. `source_selection.locate_exact_repository_path`
3. `extraction_service.get_docker_inventory`
4. `infrastructure_inventory.get_yaml_infrastructure_inventory`
5. `infrastructure_sync.build_infrastructure_sync_plan`
6. `infrastructure_inventory.infrastructure_display_label`

## Touches

- [drift_sections](../modules/drift_sections.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [extraction_service](../modules/extraction_service.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [source_selection](../modules/source_selection.md)

## Behavior

This workflow starts at `drift_view_projection._view_infrastructure_entries`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

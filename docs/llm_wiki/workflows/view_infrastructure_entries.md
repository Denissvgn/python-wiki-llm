# view_infrastructure_entries

**Entry point:** `drift_view_projection._view_infrastructure_entries`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_sections](../modules/drift_sections.md), [drift_view_projection](../modules/drift_view_projection.md), [infrastructure_inventory](../modules/infrastructure_inventory.md), [infrastructure_sync](../modules/infrastructure_sync.md), [source_selection](../modules/source_selection.md), [source_snapshot](../modules/source_snapshot.md), [validation](../modules/validation.md)

> Project every infrastructure page that a sync of this commit writes, keeps or deletes.

Names and contents follow from the sources. The accepted manifest and the
commit's own one supply the history. The latter covers several syncs on one
branch. It can move an obligation to another page, but not drop it.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_sections._wiki_root`
2. `source_selection.locate_exact_repository_path`
3. `infrastructure_sync.build_infrastructure_sync_plan`
4. `infrastructure_sync.infrastructure_page_names`
5. `infrastructure_sync.infrastructure_tombstone_markdown`
6. `validation.portable_path_key`
7. `source_snapshot.unsupported_source_summary`
8. `bootstrap_runtime._generate_infrastructure_md`
9. `infrastructure_inventory.infrastructure_display_label`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_sections](../modules/drift_sections.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `drift_view_projection._view_infrastructure_entries`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

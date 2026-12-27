# standing_pages

**Entry point:** `drift_view_projection._standing_pages`
**Modules involved:** [drift_sections](../modules/drift_sections.md), [drift_view_projection](../modules/drift_view_projection.md), [source_selection](../modules/source_selection.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Read the flow or workflow pages that a sync lists, but never writes again.

It leaves an existing page alone if no record names its source or if the
page does not look generated, because somebody may have written it. A
change cannot exempt a page that way. The accepted wiki decides about each
page that it has, and a new entry with a source needs a generated one.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_sections._wiki_root`
2. `source_selection.locate_exact_repository_path`
3. `wiki_surface.canonical_path`
4. `workflow_migration.has_generated_surface_shape`
5. `workflow_migration.has_generated_surface_shape`

## Touches

- [drift_sections](../modules/drift_sections.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [source_selection](../modules/source_selection.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `drift_view_projection._standing_pages`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

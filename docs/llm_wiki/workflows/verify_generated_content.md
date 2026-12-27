# verify_generated_content

**Entry point:** `drift_content.verify_generated_content`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_content](../modules/drift_content.md), [drift_mapping](../modules/drift_mapping.md), [drift_owners](../modules/drift_owners.md), [drift_projection](../modules/drift_projection.md), [drift_views](../modules/drift_views.md), [wiki_surface](../modules/wiki_surface.md)

> Compare actual bytes on both sides, using the accepted base rendering policy.

Full scope includes untouched generated pages, even those with no known
source owner. Use the result after the snapshot context exits. Incomplete
evidence cannot establish freshness, even when there are no mismatches.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `change_selection._safe_diff_path`
2. `wiki_surface.canonical_path`
3. `wiki_surface.canonical_path`
4. `wiki_surface.canonical_path`
5. `drift_mapping.map_affected_sections`
6. `drift_owners._generator_inventory`
7. `drift_projection.sync_basis`
8. `drift_views.ViewPage`
9. `wiki_surface.mcp_uri`
10. `drift_projection.sync_basis`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_content](../modules/drift_content.md)
- [drift_mapping](../modules/drift_mapping.md)
- [drift_owners](../modules/drift_owners.md)
- [drift_projection](../modules/drift_projection.md)
- [drift_views](../modules/drift_views.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_content.verify_generated_content`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

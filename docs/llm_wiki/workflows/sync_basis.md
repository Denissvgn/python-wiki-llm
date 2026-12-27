# sync_basis

**Entry point:** `drift_projection.sync_basis`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_owners](../modules/drift_owners.md), [drift_projection](../modules/drift_projection.md), [pack_interfaces](../modules/pack_interfaces.md), [sync_analysis](../modules/sync_analysis.md), [sync_transitions](../modules/sync_transitions.md), [wiki_surface](../modules/wiki_surface.md)

> Ask the plan of a sync, which reads the committed manifest and page names only.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `pack_interfaces.using_pack`
2. `drift_owners._generator_inventory`
3. `pack_interfaces.using_pack`
4. `bootstrap_runtime._prepare_bootstrap_page_maps`
5. `wiki_surface.canonical_path`
6. `sync_analysis.compute_sync_diff`
7. `sync_transitions.plan_page_transitions`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_owners](../modules/drift_owners.md)
- [drift_projection](../modules/drift_projection.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [sync_analysis](../modules/sync_analysis.md)
- [sync_transitions](../modules/sync_transitions.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_projection.sync_basis`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

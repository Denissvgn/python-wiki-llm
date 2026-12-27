# moves

**Entry point:** `drift_mapping._moves`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_mapping](../modules/drift_mapping.md), [drift_owners](../modules/drift_owners.md), [pack_interfaces](../modules/pack_interfaces.md), [sync_transitions](../modules/sync_transitions.md)

> Ask the planner of a sync which files and classes of the base are at another place.

A file can define a class more than once. All of its definitions move together.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `pack_interfaces.using_pack`
2. `drift_owners._generator_inventory`
3. `bootstrap_runtime._prepare_bootstrap_page_maps`
4. `sync_transitions.continued_owners`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_mapping](../modules/drift_mapping.md)
- [drift_owners](../modules/drift_owners.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [sync_transitions](../modules/sync_transitions.md)

## Behavior

This workflow starts at `drift_mapping._moves`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

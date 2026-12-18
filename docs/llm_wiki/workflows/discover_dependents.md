# discover_dependents

**Entry point:** `drift_dependents.discover_dependents`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_dependents](../modules/drift_dependents.md), [drift_facts](../modules/drift_facts.md), [drift_reachability](../modules/drift_reachability.md)

> Map source-relative owner paths plus content changes inside open_drift_snapshots.

Use the call collector's complete pre-display roster once per endpoint.
Import/receiver bindings and declared bases each have a separate work
allowance of limits.edges per endpoint, counting misses as well.
Exclude a source or an entry only if the graphs leave no unexplained gap.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `change_selection._safe_diff_path`
2. `drift_reachability._check_providers`
3. `drift_reachability._impact`
4. `drift_reachability._impact`
5. `drift_facts.RuleFacts`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_dependents](../modules/drift_dependents.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_reachability](../modules/drift_reachability.md)

## Behavior

This workflow starts at `drift_dependents.discover_dependents`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

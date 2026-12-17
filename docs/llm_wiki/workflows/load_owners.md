# load_owners

**Entry point:** `drift_sections._load_owners`
**Modules involved:** [drift_lookups](../modules/drift_lookups.md), [drift_sections](../modules/drift_sections.md), [immutable](../modules/immutable.md), [sync_analysis](../modules/sync_analysis.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_lookups.LookupBudgetError`
2. `drift_lookups.check_absent_authorities`
3. `immutable.freeze`
4. `immutable.freeze`
5. `immutable.freeze`
6. `sync_analysis._recorded_entity_pages`

## Touches

- [drift_lookups](../modules/drift_lookups.md)
- [drift_sections](../modules/drift_sections.md)
- [immutable](../modules/immutable.md)
- [sync_analysis](../modules/sync_analysis.md)

## Behavior

This workflow starts at `drift_sections._load_owners`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

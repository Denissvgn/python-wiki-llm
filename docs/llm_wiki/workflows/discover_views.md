# discover_views

**Entry point:** `drift_views.discover_views`
**Modules involved:** [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_views](../modules/drift_views.md), [validation](../modules/validation.md)

> Keep whole-page candidates even when no committed section is available.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `validation.portable_path_key`
3. `validation.portable_path_key`
4. `drift_facts.RuleFacts`

## Touches

- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_views](../modules/drift_views.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `drift_views.discover_views`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

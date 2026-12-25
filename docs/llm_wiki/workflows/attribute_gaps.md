# attribute_gaps

**Entry point:** `drift_content._attribute_gaps`
**Modules involved:** [drift_content](../modules/drift_content.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [validation](../modules/validation.md)

> Separate the gaps that this change causes from older ones.

A gap is older if the change reaches nothing that a page depends on, or if
it lies in the base alone. Otherwise both sides must have it, for a page or
an index that the change leaves as it is. Any doubt keeps the gap.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `validation.portable_path_key`
3. `drift_evidence.Collector`
4. `drift_evidence.Collector`
5. `drift_facts.RuleFacts`

## Touches

- [drift_content](../modules/drift_content.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `drift_content._attribute_gaps`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# compare_python

**Entry point:** `drift_python.compare_python`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_admission](../modules/drift_admission.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_python](../modules/drift_python.md)

> Collect selected module changes and allowlisted Python declaration changes.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_admission.Admission`
2. `drift_admission.PathOutcome`
3. `drift_evidence.Collector`
4. `drift_evidence.Collector`
5. `canonical_json.compact_text`
6. `drift_facts.FactChange`
7. `drift_facts.RuleFacts`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_admission](../modules/drift_admission.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_python](../modules/drift_python.md)

## Behavior

This workflow starts at `drift_python.compare_python`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

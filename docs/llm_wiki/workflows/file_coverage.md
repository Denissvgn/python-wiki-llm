# file_coverage

**Entry point:** `drift_content.file_coverage`
**Modules involved:** [drift_admission](../modules/drift_admission.md), [drift_content](../modules/drift_content.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md)

> Keep files and submodules visible that a sync of the same commit leaves out.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `drift_facts.RuleFacts`
3. `drift_admission.named_paths`

## Touches

- [drift_admission](../modules/drift_admission.md)
- [drift_content](../modules/drift_content.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)

## Behavior

This workflow starts at `drift_content.file_coverage`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

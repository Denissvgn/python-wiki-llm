# preview_inputs

**Entry point:** `drift_check._preview_inputs`
**Modules involved:** [drift_check](../modules/drift_check.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [knowledge_evidence](../modules/knowledge_evidence.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `knowledge_evidence.hash_json`
3. `drift_facts.RuleFacts`

## Touches

- [drift_check](../modules/drift_check.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)

## Behavior

This workflow starts at `drift_check._preview_inputs`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

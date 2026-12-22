# unavailable

**Entry point:** `drift_action._unavailable`
**Modules involved:** [drift_action](../modules/drift_action.md), [drift_check](../modules/drift_check.md), [drift_report](../modules/drift_report.md), [knowledge_evidence](../modules/knowledge_evidence.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_check._gap`
2. `drift_report.build_drift_report`
3. `knowledge_evidence.hash_json`
4. `knowledge_evidence.hash_json`

## Touches

- [drift_action](../modules/drift_action.md)
- [drift_check](../modules/drift_check.md)
- [drift_report](../modules/drift_report.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)

## Behavior

This workflow starts at `drift_action._unavailable`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

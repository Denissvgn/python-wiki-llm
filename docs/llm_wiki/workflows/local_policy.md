# local_policy

**Entry point:** `drift_check._local_policy`
**Modules involved:** [drift_check](../modules/drift_check.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [team](../modules/team.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `team.accepted_ownership`
3. `drift_facts.RuleFacts`
4. `drift_facts.RuleFacts`

## Touches

- [drift_check](../modules/drift_check.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [team](../modules/team.md)

## Behavior

This workflow starts at `drift_check._local_policy`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

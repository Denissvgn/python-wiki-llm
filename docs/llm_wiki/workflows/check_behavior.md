# check_behavior

**Entry point:** `drift_history._check_behavior`
**Modules involved:** [drift_history](../modules/drift_history.md), [drift_report](../modules/drift_report.md), [validation](../modules/validation.md), [workflow_migration](../modules/workflow_migration.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `workflow_migration.has_neutral_generated_behavior`
2. `workflow_migration.rewrite_workflow_links`
3. `validation.portable_path_key`
4. `drift_report._require`
5. `drift_report._require`

## Touches

- [drift_history](../modules/drift_history.md)
- [drift_report](../modules/drift_report.md)
- [validation](../modules/validation.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `drift_history._check_behavior`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

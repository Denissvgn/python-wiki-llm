# retained_origins

**Entry point:** `drift_history._retained_origins`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_history](../modules/drift_history.md), [validation](../modules/validation.md), [workflow_migration](../modules/workflow_migration.md)

> Corroborate a rename only for a unique exact document after link repair.

A missing guide could have been edited, moved or deleted. Similarity or a
matching label alone cannot discharge its obligations. Limit this proof to
siblings so that relative links retain their original resolution context.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `canonical_json.sha256_digest`
3. `workflow_migration.rewrite_workflow_links`
4. `canonical_json.sha256_digest`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_history](../modules/drift_history.md)
- [validation](../modules/validation.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `drift_history._retained_origins`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

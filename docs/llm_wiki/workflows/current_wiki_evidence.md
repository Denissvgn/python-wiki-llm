# current_wiki_evidence

**Entry point:** `drift_check._current_wiki_evidence`
**Modules involved:** [drift_check](../modules/drift_check.md), [drift_content](../modules/drift_content.md), [drift_ownership](../modules/drift_ownership.md), [drift_snapshots](../modules/drift_snapshots.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_snapshots.DriftSnapshots`
2. `drift_content.verify_generated_content`
3. `drift_ownership._structural`

## Touches

- [drift_check](../modules/drift_check.md)
- [drift_content](../modules/drift_content.md)
- [drift_ownership](../modules/drift_ownership.md)
- [drift_snapshots](../modules/drift_snapshots.md)

## Behavior

This workflow starts at `drift_check._current_wiki_evidence`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

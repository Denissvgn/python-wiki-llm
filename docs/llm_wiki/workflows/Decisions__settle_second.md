# Decisions__settle_second

**Entry point:** `unrecorded_pages._Decisions._settle_second`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [described_pages](../modules/described_pages.md), [merge_conflicts](../modules/merge_conflicts.md), [unrecorded_pages](../modules/unrecorded_pages.md)

> Decide between two pages for the same class or module.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `described_pages.current_texts`
2. `described_pages.recorded_texts`
3. `described_pages.recorded_texts`
4. `described_pages.recorded_texts`
5. `merge_conflicts.known_texts`
6. `bootstrap_runtime.shown_semantics`
7. `described_pages.declaration`
8. `described_pages.declaration`
9. `merge_conflicts.has_own_text`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [described_pages](../modules/described_pages.md)
- [merge_conflicts](../modules/merge_conflicts.md)
- [unrecorded_pages](../modules/unrecorded_pages.md)

## Behavior

This workflow starts at `unrecorded_pages._Decisions._settle_second`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

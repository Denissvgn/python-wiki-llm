# compare_openapi

**Entry point:** `drift_openapi.compare_openapi`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [change_selection](../modules/change_selection.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_openapi](../modules/drift_openapi.md)

> Compare explicit exports from inside an active, verified snapshot context.

Paths are repository relative and admitted independently from source
selection. Omit the option to use all policy paths pinned during capture.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `change_selection._safe_diff_path`
2. `drift_evidence.Collector`
3. `canonical_json.compact_text`
4. `drift_facts.RuleFacts`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_openapi](../modules/drift_openapi.md)

## Behavior

This workflow starts at `drift_openapi.compare_openapi`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

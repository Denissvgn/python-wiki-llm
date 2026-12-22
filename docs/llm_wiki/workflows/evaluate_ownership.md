# evaluate_ownership

**Entry point:** `drift_ownership.evaluate_ownership`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_content](../modules/drift_content.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_ownership](../modules/drift_ownership.md), [drift_report](../modules/drift_report.md), [knowledge_evidence](../modules/knowledge_evidence.md), [team](../modules/team.md)

> Run inside open_drift_snapshots. Use the result only after successful exit.

This is a PR drift check. Native integrity and write admission remain
independent requirements. In particular no disposition authorizes delivery.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `team.ownership_root`
2. `change_selection._safe_diff_path`
3. `drift_content.verify_generated_content`
4. `drift_evidence.Collector`
5. `drift_facts.RuleFacts`
6. `drift_content.manifest_present`
7. `drift_report.build_drift_report`
8. `knowledge_evidence.hash_json`
9. `knowledge_evidence.hash_json`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_content](../modules/drift_content.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_ownership](../modules/drift_ownership.md)
- [drift_report](../modules/drift_report.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [team](../modules/team.md)

## Behavior

This workflow starts at `drift_ownership.evaluate_ownership`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

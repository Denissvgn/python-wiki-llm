# map_affected_sections

**Entry point:** `drift_mapping.map_affected_sections`
**Modules involved:** [change_selection](../modules/change_selection.md), [drift_dependencies](../modules/drift_dependencies.md), [drift_dependents](../modules/drift_dependents.md), [drift_evidence](../modules/drift_evidence.md), [drift_facts](../modules/drift_facts.md), [drift_mapping](../modules/drift_mapping.md), [drift_openapi](../modules/drift_openapi.md), [drift_owners](../modules/drift_owners.md), [drift_python](../modules/drift_python.md), [drift_sections](../modules/drift_sections.md), [drift_views](../modules/drift_views.md)

> Discover candidates on both endpoints under the accepted source policy.

Keep each rule's evidence separate so a missing response cannot be hidden
by a complete response from another rule. No checkout or helper writes.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `change_selection._safe_diff_path`
2. `drift_python.compare_python`
3. `drift_dependencies.compare_dependencies`
4. `drift_openapi.compare_openapi`
5. `drift_sections.read_recorded_ownership`
6. `drift_owners.build_page_ownership`
7. `drift_dependents.discover_dependents`
8. `drift_sections.read_recorded_ownership`
9. `drift_views.paired_workflow_rosters`
10. `drift_evidence.Collector`
11. `drift_facts.RuleFacts`

## Touches

- [change_selection](../modules/change_selection.md)
- [drift_dependencies](../modules/drift_dependencies.md)
- [drift_dependents](../modules/drift_dependents.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_mapping](../modules/drift_mapping.md)
- [drift_openapi](../modules/drift_openapi.md)
- [drift_owners](../modules/drift_owners.md)
- [drift_python](../modules/drift_python.md)
- [drift_sections](../modules/drift_sections.md)
- [drift_views](../modules/drift_views.md)

## Behavior

This workflow starts at `drift_mapping.map_affected_sections`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

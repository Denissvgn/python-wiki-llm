# open_removal

**Entry point:** `drift_history._open_removal`
**Modules involved:** [drift_admission](../modules/drift_admission.md), [drift_history](../modules/drift_history.md), [drift_report](../modules/drift_report.md), [knowledge_links](../modules/knowledge_links.md), [wiki_surface](../modules/wiki_surface.md), [workflow_migration](../modules/workflow_migration.md)

> Say what the removal of a page without a proven successor leaves open.

An entry gets another page once a second one has the same name. If nobody
has written on the former page, nothing is lost with it, and only a
reference elsewhere can lead nowhere. A text of its own needs the proof.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `workflow_migration.has_generated_surface_shape`
2. `drift_report._require`
3. `workflow_migration.has_neutral_generated_behavior`
4. `knowledge_links._build_page_registry`
5. `wiki_surface.collect_wiki_pages`
6. `drift_admission.named_paths`

## Touches

- [drift_admission](../modules/drift_admission.md)
- [drift_history](../modules/drift_history.md)
- [drift_report](../modules/drift_report.md)
- [knowledge_links](../modules/knowledge_links.md)
- [wiki_surface](../modules/wiki_surface.md)
- [workflow_migration](../modules/workflow_migration.md)

## Behavior

This workflow starts at `drift_history._open_removal`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

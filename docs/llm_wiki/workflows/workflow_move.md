# workflow_move

**Entry point:** `drift_history._workflow_move`
**Modules involved:** [drift_history](../modules/drift_history.md), [drift_report](../modules/drift_report.md), [extraction_service](../modules/extraction_service.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_report._require`
2. `wiki_surface.canonical_path`
3. `drift_report._require`
4. `drift_report._require`
5. `drift_report._require`
6. `validation.portable_path_key`
7. `validation.portable_path_key`
8. `validation.portable_path_key`
9. `validation.portable_path_key`
10. `drift_report._require`
11. `drift_report._require`
12. `extraction_service._caller_components`
13. `drift_report._require`

## Touches

- [drift_history](../modules/drift_history.md)
- [drift_report](../modules/drift_report.md)
- [extraction_service](../modules/extraction_service.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_history._workflow_move`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

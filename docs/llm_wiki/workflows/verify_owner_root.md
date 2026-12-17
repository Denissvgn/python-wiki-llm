# verify_owner_root

**Entry point:** `drift_sections._verify_owner_root`
**Modules involved:** [drift_lookups](../modules/drift_lookups.md), [drift_sections](../modules/drift_sections.md), [knowledge_model](../modules/knowledge_model.md), [knowledge_packs](../modules/knowledge_packs.md), [knowledge_storage](../modules/knowledge_storage.md), [maintenance_projection](../modules/maintenance_projection.md), [maintenance_state](../modules/maintenance_state.md)

> Validate evaluated ownership even when no source selection follows.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `maintenance_projection.validate_maintenance_binding`
2. `knowledge_storage.canonical_bytes`
3. `drift_lookups.LookupBudgetError`
4. `knowledge_packs.open_knowledge_store`
5. `maintenance_projection.validate_maintenance_binding`
6. `knowledge_model._parse_bundle`
7. `maintenance_state.maintenance_state_hash`
8. `knowledge_storage.KnowledgeStorageError`

## Touches

- [drift_lookups](../modules/drift_lookups.md)
- [drift_sections](../modules/drift_sections.md)
- [knowledge_model](../modules/knowledge_model.md)
- [knowledge_packs](../modules/knowledge_packs.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [maintenance_projection](../modules/maintenance_projection.md)
- [maintenance_state](../modules/maintenance_state.md)

## Behavior

This workflow starts at `drift_sections._verify_owner_root`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

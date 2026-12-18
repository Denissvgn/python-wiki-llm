# History___init__

**Entry point:** `drift_history._History.__init__`
**Modules involved:** [drift_history](../modules/drift_history.md), [drift_report](../modules/drift_report.md), [drift_sections](../modules/drift_sections.md), [knowledge_storage_io](../modules/knowledge_storage_io.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_sections._wiki_root`
2. `drift_sections._identity`
3. `drift_report._require`
4. `knowledge_storage_io.StorageReadSession`
5. `drift_report._require`
6. `knowledge_storage_io.StorageReadSession.read`
7. `knowledge_storage_io.StorageReadSession.recheck`

## Touches

- [drift_history](../modules/drift_history.md)
- [drift_report](../modules/drift_report.md)
- [drift_sections](../modules/drift_sections.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)

## Behavior

This workflow starts at `drift_history._History.__init__`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

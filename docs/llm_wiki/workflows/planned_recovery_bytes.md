# planned_recovery_bytes

**Entry point:** `maintenance_recovery.planned_recovery_bytes`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [knowledge_governance](../modules/knowledge_governance.md), [maintenance_protocol](../modules/maintenance_protocol.md), [maintenance_recovery](../modules/maintenance_recovery.md)

> Verify reused immutable bytes and budget the two catalogs and their journals.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `maintenance_protocol.WikiWriteBasis`
2. `maintenance_protocol._recovery_parent`
3. `knowledge_governance._governance_lock_root`
4. `canonical_json.sha256_digest`
5. `canonical_json.sha256_digest`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [maintenance_recovery](../modules/maintenance_recovery.md)

## Behavior

This workflow starts at `maintenance_recovery.planned_recovery_bytes`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

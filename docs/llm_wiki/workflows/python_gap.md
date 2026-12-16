# python_gap

**Entry point:** `drift_dependents._python_gap`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_dependencies](../modules/drift_dependencies.md), [drift_dependents](../modules/drift_dependents.md), [knowledge_storage_io](../modules/knowledge_storage_io.md)

> Verify static capture against the same committed bytes as the boundary rule.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_io.read_guarded`
2. `canonical_json.sha256_digest`
3. `drift_dependencies._lexical_imports`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_dependencies](../modules/drift_dependencies.md)
- [drift_dependents](../modules/drift_dependents.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)

## Behavior

This workflow starts at `drift_dependents._python_gap`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# preview_source_facts

**Entry point:** `drift_check._preview_source_facts`
**Modules involved:** [drift_check](../modules/drift_check.md), [drift_dependencies](../modules/drift_dependencies.md), [drift_openapi](../modules/drift_openapi.md), [drift_python](../modules/drift_python.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_python.compare_python`
2. `drift_dependencies.compare_dependencies`
3. `drift_openapi.compare_openapi`

## Touches

- [drift_check](../modules/drift_check.md)
- [drift_dependencies](../modules/drift_dependencies.md)
- [drift_openapi](../modules/drift_openapi.md)
- [drift_python](../modules/drift_python.md)

## Behavior

This workflow starts at `drift_check._preview_source_facts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

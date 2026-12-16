# resolve_graph

**Entry point:** `drift_dependencies._resolve_graph`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_dependencies](../modules/drift_dependencies.md), [imports](../modules/imports.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [packages](../modules/packages.md), [python_stdlib](../modules/python_stdlib.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `packages.discover_packages`
2. `packages.stamp_inventory_packages`
3. `imports.build_module_path_resolver`
4. `python_stdlib.python_stdlib_module_names`
5. `knowledge_storage_io.read_guarded`
6. `canonical_json.sha256_digest`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_dependencies](../modules/drift_dependencies.md)
- [imports](../modules/imports.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [packages](../modules/packages.md)
- [python_stdlib](../modules/python_stdlib.md)

## Behavior

This workflow starts at `drift_dependencies._resolve_graph`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

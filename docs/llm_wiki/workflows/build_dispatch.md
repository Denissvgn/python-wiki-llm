# build_dispatch

**Entry point:** `drift_dispatch.build_dispatch`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_dispatch](../modules/drift_dispatch.md), [knowledge_storage_io](../modules/knowledge_storage_io.md), [python_bindings](../modules/python_bindings.md), [python_imports](../modules/python_imports.md)

> Narrow duplicate groups only against verified selected Python bytes.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `python_imports.PythonModuleIndex.build`
2. `knowledge_storage_io.read_guarded`
3. `canonical_json.sha256_digest`
4. `python_bindings.valid_python_constructor_facts`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_dispatch](../modules/drift_dispatch.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [python_bindings](../modules/python_bindings.md)
- [python_imports](../modules/python_imports.md)

## Behavior

This workflow starts at `drift_dispatch.build_dispatch`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

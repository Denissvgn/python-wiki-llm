# build_callable_owners

**Entry point:** `drift_callables.build_callable_owners`
**Modules involved:** [drift_callables](../modules/drift_callables.md), [python_bindings](../modules/python_bindings.md), [python_imports](../modules/python_imports.md), [source_snapshot](../modules/source_snapshot.md)

> Collect private proofs once per endpoint. Never execute selected code.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `python_imports.PythonModuleIndex.build`
2. `source_snapshot._sha256_bytes`
3. `python_bindings.valid_python_constructor_facts`

## Touches

- [drift_callables](../modules/drift_callables.md)
- [python_bindings](../modules/python_bindings.md)
- [python_imports](../modules/python_imports.md)
- [source_snapshot](../modules/source_snapshot.md)

## Behavior

This workflow starts at `drift_callables.build_callable_owners`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

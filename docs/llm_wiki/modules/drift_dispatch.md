# drift_dispatch Module

**Path:** `src/llm_wiki_cli/services/drift_dispatch.py`

## Description

Line-bound Python declaration proofs for private drift graphs.

The public extractor intentionally retains all signatures, the source spelling
of decorated nested functions and both accessors of a property. Never change
those records, or resolve an invocation by its spelling alone.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors.python_bindings` | `_definition_expressions`, `_parameters`, `_scope_names`, `import_bindings`, `valid_python_constructor_facts` |
| `.drift_reachability` | `_selected_entry_owners` |
| `.drift_snapshots` | `DriftSource` |
| `.extraction_service` | `resolve_call_edges`, `resolve_call_edges` |
| `.python_imports` | `PythonModuleIndex` |
| `.python_stdlib` | `python_stdlib_module_names` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.knowledge_storage` | `KnowledgeStorageError`, `digest` |
| `llm_wiki_engine.knowledge_storage_io` | `read_guarded` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/extractors/python_bindings.py"]
    n1["src/llm_wiki_cli/services/drift_dispatch.py"]
    n2["src/llm_wiki_cli/services/drift_reachability.py"]
    n3["src/llm_wiki_cli/services/drift_snapshots.py"]
    n4["src/llm_wiki_cli/services/drift_traversal.py"]
    n5["src/llm_wiki_cli/services/extraction_service.py"]
    n6["src/llm_wiki_cli/services/python_imports.py"]
    n7["src/llm_wiki_cli/services/python_stdlib.py"]
    n8["src/llm_wiki_engine/knowledge_storage.py"]
    n9["src/llm_wiki_engine/knowledge_storage_io.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n3 --> n5
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n5 --> n0
    n5 --> n6
    n6 --> n7
    n9 --> n8
    click n0 "../modules/python_bindings.md"
    click n1 "../modules/drift_dispatch.md"
    click n2 "../modules/drift_reachability.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/drift_traversal.md"
    click n5 "../modules/extraction_service.md"
    click n6 "../modules/python_imports.md"
    click n7 "../modules/python_stdlib.md"
    click n8 "../modules/knowledge_storage.md"
    click n9 "../modules/knowledge_storage_io.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_reachability](../modules/drift_reachability.md) |
| Inbound | [drift_traversal](../modules/drift_traversal.md) |
| Outbound | [python_bindings](../modules/python_bindings.md) |
| Outbound | [drift_reachability](../modules/drift_reachability.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [extraction_service](../modules/extraction_service.md) |
| Outbound | [python_imports](../modules/python_imports.md) |
| Outbound | [python_stdlib](../modules/python_stdlib.md) |
| Outbound | [knowledge_storage](../modules/knowledge_storage.md) |
| Outbound | [knowledge_storage_io](../modules/knowledge_storage_io.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Dispatch](../entities/Dispatch.md) | 30 | — | — |
| [_AliasWalk](../entities/AliasWalk.md) | 416 | — | One bounded search across selected imports, re-exports and local aliases. |
| [_PossibleAccess](../entities/PossibleAccess.md) | 715 | — | Only keep the facts needed after all selected aliases have been scanned. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_scope` | `(body)` | — | — |
| `_overloads` | `(nodes, module, shadow, data, path, modules)` | — | — |
| `_property` | `(nodes, module, shadow)` | — | — |
| `_direct_attributes` | `(method)` | — | Stay in the receiver's scope, including definition-time expressions. |
| `_accesses` | `(cls, path, properties, ordinary)` | — | Only direct, unshadowed instance accesses. Augmented assignment uses both. |
| `_collect` | `(dispatch, tree, path, data, modules, seen, module, unrelated)` | — | — |
| `_dotted` | `(expr)` | — | — |
| `_call_site` | `(call)` | — | — |
| `_value_references` | `(value)` | — | Possible values, retaining the difference between a function and its result. |
| `_assignment_references` | `(target, value)` | — | Keep matching unpacked positions when known, all possibilities otherwise. |
| `_forwarded_names` | `(fn)` | — | Unchanged parameters and transparent copies in a straight-line helper. |
| `_reference_aliases` | `(tree, path, modules, origins)` | — | Possible aliases are only negative evidence, never authority for a call. |
| `_aliases_for_reference` | `(aliases, symbol)` | — | Keep the unwritten suffix when following a receiver or module alias. |
| `_replacements` | `(walk, mutations, candidates, dispatch)` | — | A possible replacement invalidates proof without inventing a target. |
| `_module_names` | `(module, path, data, modules)` | — | Direct module bindings only. A from-import may instead be an object. |
| `_import_receivers` | `(body, path, modules)` | — | A later namespace write may invalidate a module's *final* binding. |
| `_literal_name` | `(expr)` | — | — |
| `_descriptor` | `(properties, member)` | — | — |
| `_reflective_accesses` | `(walk, calls, properties, dispatch, mutations, candidates)` | — | Resolve possible operations after scanning, independent of file order. |
| `_scan_references` | `(tree, path, data, modules, properties, seen, dispatch, origins, mutations, module, calls, returns)` | — | Locate a missing edge at its lexical owner, including indirect accessors. |
| `_invalidate` | `(dispatch, inventory, replaced)` | — | — |
| `_missing_writer_targets` | `(source, inventory, missing, modules, ordinary)` | — | Retain every entry and internal target, including implicit console roots. |
| `build_dispatch` | `(source: DriftSource, inventory: dict) -> Dispatch` | — | Narrow duplicate groups only against verified selected Python bytes. |

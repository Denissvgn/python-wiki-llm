# drift_callables Module

**Path:** `src/llm_wiki_cli/services/drift_callables.py`

## Description

Private, source-bound evidence for Python calls without a function record.

Construction is split into local synthetic operations and *required* delegates.
A delegate is a graph edge, not evidence that the callee was evaluated. An
unproven class or guard has no entry and must remain unknown at the use site.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors.python_bindings` | `_scope_names`, `import_bindings`, `valid_python_constructor_facts` |
| `..extractors.python_extractor` | `_extract_data_effects`, `_extract_import_aliases`, `_extract_module_globals`, `_is_main_guard` |
| `.drift_snapshots` | `DriftEndpoint` |
| `.python_imports` | `PythonModuleIndex` |
| `.python_stdlib` | `python_stdlib_module_names` |
| `.source_snapshot` | `_sha256_bytes` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `builtins` | `builtins` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `dataclass`, `replace` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/extractors/python_bindings.py"]
    n1["src/llm_wiki_cli/extractors/python_extractor.py"]
    n2["src/llm_wiki_cli/services/drift_callables.py"]
    n3["src/llm_wiki_cli/services/drift_reachability.py"]
    n4["src/llm_wiki_cli/services/drift_snapshots.py"]
    n5["src/llm_wiki_cli/services/drift_traversal.py"]
    n6["src/llm_wiki_cli/services/python_imports.py"]
    n7["src/llm_wiki_cli/services/python_stdlib.py"]
    n8["src/llm_wiki_cli/services/source_snapshot.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n2 --> n4
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n3 --> n2
    n3 --> n4
    n4 --> n8
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n6 --> n7
    click n0 "../modules/python_bindings.md"
    click n1 "../modules/python_extractor.md"
    click n2 "../modules/drift_callables.md"
    click n3 "../modules/drift_reachability.md"
    click n4 "../modules/drift_snapshots.md"
    click n5 "../modules/drift_traversal.md"
    click n6 "../modules/python_imports.md"
    click n7 "../modules/python_stdlib.md"
    click n8 "../modules/source_snapshot.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_reachability](../modules/drift_reachability.md) |
| Inbound | [drift_traversal](../modules/drift_traversal.md) |
| Outbound | [python_bindings](../modules/python_bindings.md) |
| Outbound | [python_extractor](../modules/python_extractor.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [python_imports](../modules/python_imports.md) |
| Outbound | [python_stdlib](../modules/python_stdlib.md) |
| Outbound | [source_snapshot](../modules/source_snapshot.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CallableProof](../entities/CallableProof.md) | 29 | — | — |
| [_Unknown](../entities/Unknown.md) | 36 | `ValueError` | No static proof for this declaration. |
| [_ValueScope](../entities/ValueScope.md) | 137 | `set[str]` | Potentially shadowed names, with separate identities for comprehension targets. |
| [_MutationPaths](../entities/MutationPaths.md) | 523 | — | — |
| [_CallableModule](../entities/CallableModule.md) | 1221 | — | Resolve direct bindings only, using the original declaration and captured facts. |
| [_Field](../entities/Field.md) | 1418 | — | — |
| [_Declaration](../entities/Declaration.md) | 1653 | — | — |
| [_Construction](../entities/Construction.md) | 1849 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_require` | `(condition)` | — | — |
| `_record` | `(rows, node)` | — | — |
| `_plain_function` | `(node)` | — | — |
| `_reference` | `(expr)` | — | — |
| `_arguments` | `(expr)` | — | Ordinary names used to track potentially aliased call targets. |
| `_parameter_slots` | `(args)` | — | Yield each formal once, its accepted call slots and its possible default. |
| `_candidate_slots` | `(bindings, fn, slot)` | — | An unpacked positional argument can fill any remaining positional slot. |
| `_lambda_name` | `(node)` | — | — |
| `_values` | `(expr, module, shadow)` | — | Possible class-bearing value paths, including inputs to opaque operations. |
| `_produced_values` | `(fn, module, shadow)` | — | Include every value a caller could obtain by calling, iterating or awaiting. |
| `_unpacked` | `(target)` | — | Every binding can receive a produced value when positions are unknown. |
| `_pattern_bindings` | `(pattern, subjects, module, shadow, results)` | — | Connect captures to all possible contents, without relying on a case matching. |
| `_member_results` | `(cls, name, values, results)` | — | — |
| `_class_members` | `(node)` | — | Include alternatives in control flow, keeping nested declarations separate. |
| `_class_results` | `(node, module, shadow, results)` | — | Over-approximate explicit and implicit member results from selected syntax. |
| `_aliases` | `(tree)` | — | Possible aliases only. Never use these flow-insensitive edges as proof of identity. |
| `_read_only_parameters` | `(module, tree, shadow)` | — | Prove direct uses of a type argument without allowing aliases or handoff. |
| `_receiver_arguments` | `(expr)` | — | Every possible value must have a name. An empty path denotes a gap. |
| `_dispatch_receiver` | `(expr)` | — | Track the class even for writes to its method's implementation. |
| `_literal_member` | `(expr, module, shadow)` | — | Reduce only unshadowed, literal lookups to an ordinary reference. |
| `_compared_name` | `(module, functions, shadow, callee, index, active = ())` | — | Prove a slot-name argument is only used for equality checks. |
| `_mutator_names` | `(imports, assignments)` | — | Possible setter aliases. A competing binding cannot rule out a write. |
| `_receiver_ref` | `(value, module, functions, shadow, queries)` | — | — |
| `_constant_loop_members` | `(tree)` | — | Exclude direct loop uses only when every iteration supplies an inert name. |
| `_mutation_paths` | `(tree, module)` | — | Keep possible bindings, including alternatives that cannot prove identity. |
| `_exposed_classes` | `(paths, modules, sinks, forwarded = None)` | — | Propagate only selected identities across value-producing operations. |
| `_forwarded_inputs` | `(paths)` | — | Project actuals through scoped aliases without copying every ordinary argument. |
| `_modified_imports` | `(paths, modules)` | — | Follow writes across modules, including chained re-exports and aliases. |
| `_metadata_visitor` | `(module, function)` | — | Prove a helper walks a namespace without replacing dispatch or bindings. |
| `_options` | `(call, choices)` | — | — |
| `_flag` | `(options, key, default: bool) -> bool` | — | — |
| `_factory` | `(module, value, shadow)` | — | — |
| `_ordinary_alias` | `(module, expr)` | — | Keep ordinary generic and union aliases distinct from field-control annotations. |
| `_ordinary_member` | `(module, name, member, annotation, modified)` | — | Prove the assigned type on an ordinary local namespace class. |
| `_union_dispatch` | `(target, providers, modified)` | — | Prove type.__or__ and type.__ror__ without invoking a selected metaclass. |
| `_field_control` | `(module, annotation, shadow, providers, modified, quoted, *, operand = False)` | — | Only proven type names, subscriptions and ordinary unions can be fields. |
| `_fields` | `(module, node, options, shadow, providers, modified)` | — | — |
| `_receiver_dispatch` | `(node, roots)` | — | Track members reached via this instance, independent of static edge ownership. |
| `_declaration` | `(module, node, providers, modified)` | — | — |
| `_guard_path` | `(module, guard, node, call)` | — | Resolve direct pathlib writes, including (Path(...) / 'name').write_text(...). |
| `_guard` | `(module, tree)` | — | — |
| `_construct` | `(declaration, parent)` | — | — |
| `_base` | `(name)` | — | — |
| `build_callable_owners` | `(endpoint: DriftEndpoint, inventory: dict) -> dict[Owner, CallableProof]` | — | Collect private proofs once per endpoint. Never execute selected code. |

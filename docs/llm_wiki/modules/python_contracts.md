# python_contracts Module

**Path:** `src/llm_wiki_cli/extractors/python_contracts.py`

## Description

Pure AST helpers for reconstructable Python declaration contracts.

The helpers in this module deliberately operate on syntax only.  They never
import or evaluate the inspected project, which keeps extraction deterministic
and safe for applications whose imports have startup side effects.

Cross-module model inference and TypedDict presence use imports that match captured module bindings. Dependency-only imports inside classes or functions cannot supply or shadow module model aliases.

## Imports

| Source | Symbols |
|--------|---------|
| `..services.python_imports` | `module_binding_imports` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections.abc` | `Callable`, `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/extractors/python_contracts.py"]
    n1["src/llm_wiki_cli/extractors/python_extractor.py"]
    n2["src/llm_wiki_cli/services/drift_python.py"]
    n3["src/llm_wiki_cli/services/extraction_service.py"]
    n4["src/llm_wiki_cli/services/python_imports.py"]
    n0 --> n4
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n4
    click n0 "../modules/python_contracts.md"
    click n1 "../modules/python_extractor.md"
    click n2 "../modules/drift_python.md"
    click n3 "../modules/extraction_service.md"
    click n4 "../modules/python_imports.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [python_extractor](../modules/python_extractor.md) |
| Inbound | [drift_python](../modules/drift_python.md) |
| Inbound | [extraction_service](../modules/extraction_service.md) |
| Outbound | [python_imports](../modules/python_imports.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `expression_to_str` | `(node: ast.AST \| None) -> str` | — | Return canonical, readable Python syntax for *node*. |
| `reference_to_str` | `(node: ast.AST \| None) -> str` | — | Return a dotted name for a simple name/attribute expression. |
| `normalize_reference` | `(node_or_name: ast.AST \| str \| None, import_aliases: Mapping[str, str]) -> str` | — | Resolve the root binding of a simple reference through imports. |
| `_argument_record` | `(arg: ast.arg, kind: str) -> dict` | — | — |
| `extract_parameters` | `(args: ast.arguments, *, omit_method_receiver: bool = False) -> list[dict]` | — | Return all parameters in declaration order with explicit kinds. |
| `_subscript_elements` | `(node: ast.Subscript) -> list[ast.AST]` | — | — |
| `_unwrap_annotated` | `(annotation: ast.AST, import_aliases: Mapping[str, str]) -> tuple[ast.AST, list[ast.AST]]` | — | — |
| `_is_none_annotation` | `(node: ast.AST) -> bool` | — | — |
| `_parse_forward_annotation` | `(node: ast.AST) -> ast.AST` | — | — |
| `annotation_is_nullable` | `(annotation: ast.AST, import_aliases: Mapping[str, str]) -> bool` | — | Whether an annotation explicitly permits ``None``. |
| `literal_values` | `(annotation: ast.AST, import_aliases: Mapping[str, str]) -> list[str]` | — | Collect declared values from nested ``Literal`` annotations. |
| `_is_ellipsis` | `(node: ast.AST \| None) -> bool` | — | — |
| `_literal_string` | `(node: ast.AST \| None) -> str \| None` | — | — |
| `_field_call` | `(node: ast.AST \| None, import_aliases: Mapping[str, str]) -> ast.Call \| None` | — | — |
| `_unknown` | `(property_name: str, node: ast.AST) -> dict[str, str]` | — | — |
| `_parse_examples` | `(node: ast.AST) -> list[str]` | — | — |
| `_is_static_literal` | `(node: ast.AST) -> bool` | — | — |
| `_example_nodes` | `(node: ast.AST) -> list[ast.AST]` | — | — |
| `_apply_field_call` | `(result: dict, call: ast.Call, import_aliases: Mapping[str, str]) -> None` | — | — |
| `extract_class_attributes` | `(node: ast.ClassDef, import_aliases: Mapping[str, str]) -> list[dict]` | — | Extract normalized annotated attributes and Pydantic field metadata. |
| `normalized_bases` | `(node: ast.ClassDef, import_aliases: Mapping[str, str]) -> list[str]` | — | — |
| `class_kind` | `(node: ast.ClassDef, import_aliases: Mapping[str, str]) -> str` | — | — |
| `is_pydantic_model` | `(node: ast.ClassDef, import_aliases: Mapping[str, str]) -> bool` | — | — |
| `is_typed_dict` | `(node: ast.ClassDef, import_aliases: Mapping[str, str]) -> bool` | — | — |
| `finalize_model_kinds` | `(classes: list[dict]) -> None` | — | Propagate known model classification through local subclasses. |
| `_finalize_local_model_kind` | `(classes: list[dict], model_kind: str) -> None` | — | — |
| `finalize_inventory_model_kinds` | `(inventory: Mapping[str, dict], *, module_candidates: Callable[[str, str], set[str]] \| None = None) -> None` | — | Resolve imported model bases and apply declared TypedDict key contracts. |
| `_finalize_inventory_model_kind` | `(inventory: Mapping[str, dict], model_kind: str, module_candidates: Callable[[str, str], set[str]] \| None) -> None` | — | — |
| `_inventory_import_aliases` | `(imports: list[dict]) -> dict[str, str]` | — | — |
| `_typed_dict_required_override` | `(annotation: ast.AST, aliases: Mapping[str, str]) -> bool \| None` | — | — |
| `_apply_typed_dict_presence` | `(item: dict, aliases: Mapping[str, str]) -> None` | — | — |
| `extract_enum_attributes` | `(node: ast.ClassDef) -> list[dict]` | — | Extract declared Enum member expressions without executing them. |
| `_config_entry` | `(name: str, value: ast.AST, source: str, line: int) -> dict` | — | — |
| `_config_entries_from_call` | `(call: ast.Call, source: str) -> list[dict]` | — | — |
| `_config_entries_from_dict` | `(node: ast.Dict, source: str) -> list[dict]` | — | — |
| `extract_model_config` | `(node: ast.ClassDef, import_aliases: Mapping[str, str]) -> list[dict]` | — | Extract Pydantic v1/v2 model configuration assignments. |
| `extract_validator` | `(node: ast.FunctionDef \| ast.AsyncFunctionDef, import_aliases: Mapping[str, str]) -> dict \| None` | — | Return normalized Pydantic validator metadata for a method. |
| `type_alias_record` | `(name: str, value: ast.AST, line: int, import_aliases: Mapping[str, str], *, deep: bool, inferred: bool = False, type_params: list[str] \| None = None) -> dict` | — | — |
| `explicit_type_alias` | `(node: ast.AnnAssign, import_aliases: Mapping[str, str], *, deep: bool) -> dict \| None` | — | — |
| `inferred_type_alias` | `(node: ast.Assign, import_aliases: Mapping[str, str], *, deep: bool) -> dict \| None` | — | — |

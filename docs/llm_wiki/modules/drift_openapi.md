# drift_openapi Module

**Path:** `src/llm_wiki_cli/services/drift_openapi.py`

## Description

Compare the rendered HTTP surface of policy-owned OpenAPI exports.

## Imports

| Source | Symbols |
|--------|---------|
| `.api_contracts` | `_HTTP_METHODS`, `_OPENAPI_INPUT_LIMIT`, `ApiContractError`, `_json_pointer`, `_path_contains_link_or_reparse`, `load_openapi_document` |
| `.api_diff` | `_UNCERTAIN_SCHEMA`, `_route`, `_wire_key` |
| `.change_selection` | `_safe_diff_path` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `FactChange`, `RuleFacts`, `SourceFact` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterable`, `Iterator`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `compact_text` |
| `pathlib` | `Path` |
| `re` | `re` |
| `typing` | `Any`, `TypeGuard` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/api_contracts.py"]
    n1["src/llm_wiki_cli/services/api_diff.py"]
    n2["src/llm_wiki_cli/services/change_selection.py"]
    n3["src/llm_wiki_cli/services/drift_check.py"]
    n4["src/llm_wiki_cli/services/drift_evidence.py"]
    n5["src/llm_wiki_cli/services/drift_facts.py"]
    n6["src/llm_wiki_cli/services/drift_mapping.py"]
    n7["src/llm_wiki_cli/services/drift_openapi.py"]
    n8["src/llm_wiki_cli/services/drift_snapshots.py"]
    n9["src/llm_wiki_engine/canonical_json.py"]
    n1 --> n0
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n4 --> n9
    n5 --> n4
    n6 --> n2
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n8
    n7 --> n9
    n8 --> n2
    n8 --> n9
    click n0 "../modules/api_contracts.md"
    click n1 "../modules/api_diff.md"
    click n2 "../modules/change_selection.md"
    click n3 "../modules/drift_check.md"
    click n4 "../modules/drift_evidence.md"
    click n5 "../modules/drift_facts.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/drift_openapi.md"
    click n8 "../modules/drift_snapshots.md"
    click n9 "../modules/canonical_json.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_check](../modules/drift_check.md) |
| Inbound | [drift_mapping](../modules/drift_mapping.md) |
| Outbound | [api_contracts](../modules/api_contracts.md) |
| Outbound | [api_diff](../modules/api_diff.md) |
| Outbound | [change_selection](../modules/change_selection.md) |
| Outbound | [drift_evidence](../modules/drift_evidence.md) |
| Outbound | [drift_facts](../modules/drift_facts.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_WireParameters](../entities/WireParameters.md) | 65 | — | — |
| [_Operation](../entities/Operation.md) | 71 | — | — |
| [_Spec](../entities/Spec.md) | 80 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_token` | `(value: object) -> TypeGuard[str]` | — | — |
| `_extension` | `(key: object) -> bool` | — | — |
| `_misspelled_fields` | `(value: Mapping, fields: set[str]) -> set[str]` | — | Recognize common spelling variants of just the fields this rule reads. |
| `_close_spelling` | `(left: str, right: str) -> bool` | — | Localize a typo of one character, including a neighboring transposition. |
| `_closed_fields` | `(value: Mapping, allowed: set[str], projected: set[str]) -> tuple[set[str], bool]` | — | Qualify unknown keys and localize those resembling a projected field. |
| `_local_objects` | `(raw: Any, document: _Document) -> Iterator[Mapping]` | — | — |
| `_resolve_fields` | `(raw: Any, document: _Document, fields: set[str], *, allowed: set[str] \| None = None) -> tuple[Mapping \| None, set[str]]` | — | Track ambiguous projected keys through each local reference wrapper. |
| `_check_mapping_keys` | `(candidate: Path, format_name: str) -> None` | — | Reject duplicate keys that the shared loader would silently collapse. |
| `_parameters` | `(inherited: Any, local: Any, document: _Document, path: str) -> _WireParameters \| None` | — | — |
| `_nested_requirements` | `(content: Mapping[str, Any], document: _Document) -> dict[str, list[str]] \| None` | — | Observe plain property requirements without expanding recursive schemas. |
| `_path_item` | `(raw: Any, document: _Document) -> Mapping \| None` | — | Resolve local reference chains whose wrappers leave the HTTP facts unambiguous. |
| `_qualify_path_fields` | `(item: Mapping, shape: str, spec: _Spec) -> bool` | — | Keep known methods and qualify absences against a malformed method roster. |
| `_read_operations` | `(document: _Document) -> _Spec` | — | — |
| `_observe` | `(endpoint: DriftEndpoint, path: str, collector: Collector, rule: str) -> tuple[_Spec \| None, dict]` | — | — |
| `_changes` | `(path: str, base: _Spec, head: _Spec) -> list[FactChange]` | — | — |
| `compare_openapi` | `(snapshots: DriftSnapshots, *, spec_paths: Iterable[str] \| None = None, rule: str = 'openapi') -> RuleFacts` | — | Compare explicit exports from inside an active, verified snapshot context. |

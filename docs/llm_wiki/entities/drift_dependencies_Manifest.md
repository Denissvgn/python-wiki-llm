# _Manifest

**Location:** `src/llm_wiki_cli/services/drift_dependencies.py:430`
**Kind:** Class
**Bases:** —
**Module:** [drift_dependencies](../modules/drift_dependencies.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Manifest` in `src/llm_wiki_cli/services/drift_dependencies.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `present` | `bool` | *required* | — |
| `entries` | `dict[_Declaration, set[str]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `uncertain` | `set[_Declaration]` | `field(default_factory=set)` | — |
| `omitted` | `int` | `0` | — |
| `unknown_entries` | `bool` | `False` | — |
| `read_error` | `str \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `complete` | `() -> bool` | `@property` | — |
| `unsupported` | `() -> None` | — | — |
| `add` | `(group: str, text: object) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Manifest (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n1["_manifest (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n2["_manifest_changes (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n3["_manifest_row (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n4["_project_manifest (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n5["_requirements_manifest (src/llm_wiki_cli/services/drift_dependencies.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_dependencies.md"
    click n1 "../modules/drift_dependencies.md"
    click n2 "../modules/drift_dependencies.md"
    click n3 "../modules/drift_dependencies.md"
    click n4 "../modules/drift_dependencies.md"
    click n5 "../modules/drift_dependencies.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dependencies](../modules/drift_dependencies.md) | 3 | `entries`, `omitted`, `present`, `read_error`, `uncertain`, `unknown_entries` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_manifest` | call | [drift_dependencies](../modules/drift_dependencies.md) | 3 |
| `_manifest` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_manifest_changes` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_manifest_row` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_project_manifest` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |
| `_requirements_manifest` | type_reference | [drift_dependencies](../modules/drift_dependencies.md) | — |

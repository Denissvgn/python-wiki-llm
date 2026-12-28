# _Definition

**Location:** `src/llm_wiki_cli/services/page_custody.py:114`
**Kind:** Class
**Bases:** —
**Module:** [page_custody](../modules/page_custody.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What is known about one class, from the source or from the last sync.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `owner` | `ManifestPageSource` | *required* | — |
| `description` | `str` | `''` | — |
| `members` | `frozenset[str]` | `frozenset()` | — |
| `texts` | `Mapping[str, str]` | `field(default_factory=dict)` | — |
| `record` | `Mapping \| None` | `field(default=None, repr=False)` | — |
| `language` | `object` | `None` | — |
| `structure` | `str \| None` | `None` | — |
| `unchanged` | `bool` | `False` | — |
| `forgotten` | `bool` | `False` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `traits` | `() -> _Traits` | `@property` | — |
| `number` | `() -> int` | `@property` | — |
| `says` | `() -> frozenset[tuple[str, str]]` | `@cached_property` | All texts of the class. They tell its versions apart better than the names of its members. |
| `rewords` | `(earlier: _Definition) -> bool` | — | Whether both say something about the same thing, but not the same. Nobody does that by copying a method. |
| `extends` | `(earlier: _Definition) -> bool` | — | Whether everything is still there, and only more has come. |
| `words` | `() -> frozenset[str]` | `@cached_property` | — |
| `observation` | `() -> dict \| None` | `@cached_property` | — |
| `_structures` | `() -> dict[int, str]` | `@cached_property` | — |
| `_has_structure` | `(structure: str \| None, numbers: Iterable[int]) -> bool` | — | The recorded hash covers the name and position of a class, but no documentation. |
| `same_structure` | `(earlier: _Definition) -> bool` | — | A definition that is gone can have moved to a higher number since then. Two recorded ones only have texts. |
| `is_back` | `(earlier: _Definition) -> bool` | — | Whether ``earlier`` was exactly this definition in exactly this file. |
| `changes` | `(earlier: _Definition) -> int` | — | Count the edits that lead from an earlier definition to this one. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Definition (src/llm_wiki_cli/services/page_custody.py)"]
    n1["_current_definitions (src/llm_wiki_cli/services/page_custody.py)"]
    n2["_Definition.changes (src/llm_wiki_cli/services/page_custody.py)"]
    n3["_Definition.extends (src/llm_wiki_cli/services/page_custody.py)"]
    n4["_Definition.is_back (src/llm_wiki_cli/services/page_custody.py)"]
    n5["_Definition.rewords (src/llm_wiki_cli/services/page_custody.py)"]
    n6["_Definition.same_structure (src/llm_wiki_cli/services/page_custody.py)"]
    n7["_match (src/llm_wiki_cli/services/page_custody.py)"]
    n8["_Recorded.definitions (src/llm_wiki_cli/services/page_custody.py)"]
    n9["_recorded_definition (src/llm_wiki_cli/services/page_custody.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/page_custody.md"
    click n1 "../modules/page_custody.md"
    click n2 "../modules/page_custody.md"
    click n3 "../modules/page_custody.md"
    click n4 "../modules/page_custody.md"
    click n5 "../modules/page_custody.md"
    click n6 "../modules/page_custody.md"
    click n7 "../modules/page_custody.md"
    click n8 "../modules/page_custody.md"
    click n9 "../modules/page_custody.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [page_custody](../modules/page_custody.md) | 12 | `description`, `forgotten`, `language`, `members`, `owner`, `record`, `structure`, `texts`, `unchanged` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_current_definitions` | call | [page_custody](../modules/page_custody.md) | 1 |
| `_current_definitions` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Definition.changes` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Definition.extends` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Definition.is_back` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Definition.rewords` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Definition.same_structure` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_match` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Recorded.definitions` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_recorded_definition` | call | [page_custody](../modules/page_custody.md) | 1 |
| `_recorded_definition` | type_reference | [page_custody](../modules/page_custody.md) | — |

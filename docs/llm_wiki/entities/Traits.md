# _Traits

**Location:** `src/llm_wiki_cli/services/page_custody.py:234`
**Kind:** Class
**Bases:** —
**Module:** [page_custody](../modules/page_custody.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What tells the classes with one name in a file, or the file itself, from others.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `summaries` | `frozenset[str]` | *required* | — |
| `members` | `frozenset[str]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `of` | `(semantics: Mapping, name: str) -> _Traits` | `@classmethod` | — |
| `of_module` | `(semantics: Mapping) -> _Traits` | `@classmethod` | — |
| `differs` | `(other: _Traits) -> bool` | — | — |
| `words` | `() -> frozenset[str]` | `@property` | — |
| `contradicts` | `(other: _Traits) -> bool` | — | Whether both are described, but not alike, and hardly share a member. |
| `unrelated` | `(other: _Traits) -> bool` | — | Whether only the name speaks for a declaration at another place, and everything else against it. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Traits (src/llm_wiki_cli/services/page_custody.py)"]
    n1["_Definition.traits (src/llm_wiki_cli/services/page_custody.py)"]
    n2["_moved_files (src/llm_wiki_cli/services/page_custody.py)"]
    n3["_moved_files.#60;locals#62;.traits (src/llm_wiki_cli/services/page_custody.py)"]
    n4["_Traits.contradicts (src/llm_wiki_cli/services/page_custody.py)"]
    n5["_Traits.differs (src/llm_wiki_cli/services/page_custody.py)"]
    n6["_Traits.of (src/llm_wiki_cli/services/page_custody.py)"]
    n7["_Traits.of_module (src/llm_wiki_cli/services/page_custody.py)"]
    n8["_Traits.unrelated (src/llm_wiki_cli/services/page_custody.py)"]
    n9["are_unrelated (src/llm_wiki_cli/services/page_custody.py)"]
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
| [page_custody](../modules/page_custody.md) | 6 | `members`, `summaries` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Definition.traits` | call | [page_custody](../modules/page_custody.md) | 1 |
| `_Definition.traits` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_moved_files` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_moved_files.<locals>.traits` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Traits.contradicts` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Traits.differs` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Traits.of` | call | [page_custody](../modules/page_custody.md) | 1 |
| `_Traits.of` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Traits.of_module` | call | [page_custody](../modules/page_custody.md) | 1 |
| `_Traits.of_module` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_Traits.unrelated` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `are_unrelated` | call | [page_custody](../modules/page_custody.md) | 1 |

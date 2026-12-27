# _Page

**Location:** `src/llm_wiki_cli/services/governed_names.py:46`
**Kind:** Class
**Bases:** —
**Module:** [governed_names](../modules/governed_names.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A page after the sync, with what it describes now and before.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `old_path` | `str \| None` | *required* | — |
| `owner` | `ManifestPageSource` | *required* | — |
| `earlier_owner` | `ManifestPageSource \| None` | *required* | — |
| `former` | `bool` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `name` | `() -> str` | `@property` | — |
| `before` | `() -> str` | `@property` | — |
| `places` | `() -> set[_Place]` | `@property` | — |
| `stays` | `() -> bool` | `@property` | Whether its class or module is, or was, in the same file as before. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Page (src/llm_wiki_cli/services/governed_names.py)"]
    n1["_pages (src/llm_wiki_cli/services/governed_names.py)"]
    n2["_taken (src/llm_wiki_cli/services/governed_names.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/governed_names.md"
    click n1 "../modules/governed_names.md"
    click n2 "../modules/governed_names.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [governed_names](../modules/governed_names.md) | 4 | `earlier_owner`, `former`, `old_path`, `owner`, `path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_pages` | call | [governed_names](../modules/governed_names.md) | 2 |
| `_pages` | type_reference | [governed_names](../modules/governed_names.md) | — |
| `_taken` | type_reference | [governed_names](../modules/governed_names.md) | — |

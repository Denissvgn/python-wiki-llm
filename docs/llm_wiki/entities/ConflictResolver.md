# ConflictResolver

**Location:** `src/llm_wiki_cli/services/wiki_merge.py:581`
**Kind:** Class
**Bases:** —
**Module:** [wiki_merge](../modules/wiki_merge.md)

## Description

Combine the files in conflict for the current source, as far as nobody has to decide.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(commits: WikiCommits, inventory: dict[str, dict], kept: SyncManifest \| None, source: Source \| None = None)` | — | — |
| `resolve` | `(path: str, fresh: str \| None = None) -> Resolution \| None` | — | Combine both versions of a file. Return nothing if it can only be generated anew. |
| `_page_of` | `(path: str, text: str) -> Resolution \| None` | `@staticmethod` | Take a page as it is, if it is one of a class or module. |
| `_is_mixed` | `(path: str, files: Versions) -> bool` | — | Whether a conflict has the pages of different classes or files. Git takes similar pages for each other. |
| `_recorded` | `(path: str) -> Resolution \| None` | — | Combine the page of a class or module, if a side has recorded it. |
| `_combined` | `(path: str, files: Versions, fresh: str \| None, page: str \| None = None) -> Resolution \| None` | — | — |
| `modules` | `() -> Mapping[str, str]` | `@cached_property` | — |
| `entities` | `() -> Mapping[tuple[str, str, int], str]` | `@cached_property` | — |
| `_classes` | `(source: str, name: str \| None) -> list[dict]` | — | — |
| `_is_current` | `(declaration: Declaration) -> bool` | — | — |
| `_generated` | `(path: str, declaration: Declaration) -> str \| None` | — | Return the page that the current source generates for a class or module, if it is still there. |
| `_known` | `(declarations: set[Declaration]) -> dict[str, Any]` | — | Collect what a sync of any side has written for these classes or modules, the current source first. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ConflictResolver (src/llm_wiki_cli/services/wiki_merge.py)"]
    n1["resolve_conflicts (src/llm_wiki_cli/services/team.py)"]
    n1 --> n0
    click n0 "../modules/wiki_merge.md"
    click n1 "../modules/team.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_merge](../modules/wiki_merge.md) | 12 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `resolve_conflicts` | call | [team](../modules/team.md) | 1 |

# _Records

**Location:** `src/llm_wiki_cli/services/unrecorded_pages.py:365`
**Kind:** Class
**Bases:** —
**Module:** [unrecorded_pages](../modules/unrecorded_pages.md)

## Description

The manifest with the pages of other branches.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(search: _Search)` | — | — |
| `_name` | `(found: _Found) -> str` | — | Return the name of a page in the manifest. Another page can have that of its file. |
| `add` | `(found: _Found, record: _Record \| None, current: ManifestPageSource \| None) -> str` | — | Record a page as if this branch had written it, for its current declaration or as a former one. Return its name. |
| `finish` | `(hashes: Mapping[str, str]) -> SyncManifest` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Records (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1["_Decisions.__init__ (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n2["with_unrecorded_pages (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/unrecorded_pages.md"
    click n1 "../modules/unrecorded_pages.md"
    click n2 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unrecorded_pages](../modules/unrecorded_pages.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Decisions.__init__` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `with_unrecorded_pages` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |

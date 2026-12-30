# _Decisions

**Location:** `src/llm_wiki_cli/services/unrecorded_pages.py:463`
**Kind:** Class
**Bases:** —
**Module:** [unrecorded_pages](../modules/unrecorded_pages.md)

## Description

Give every page of another branch a place.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(records: _Records, pages: list[_Found], generate: Callable[[ManifestPageSource], str \| None])` | — | — |
| `_own_page` | `(current: ManifestPageSource) -> str \| None` | — | — |
| `_has_page` | `(current: ManifestPageSource) -> bool` | — | — |
| `settle` | `(found: _Found) -> None` | — | — |
| `_part` | `(found: _Found, record: _Record \| None, current: ManifestPageSource) -> _Part` | — | — |
| `_own_record` | `(path: str, owner: ManifestPageSource) -> _Record \| None` | — | Return the record of a page that has been ours all the time. |
| `_combined` | `(parts: list[_Part], page: str, current: ManifestPageSource, known: Mapping) -> tuple[Combined \| None, list[Dropped]]` | — | Add the texts of all branches in their order, on the given page. Return them with those that somebody has decided against. |
| `_place_of` | `(part: _Part) -> tuple[str, str] \| None` | — | Return a commit that has this version of a page, with its name there. Somebody can have edited the page since the merge. |
| `_settle_former` | `(found: _Found, record: _Record \| None) -> None` | — | — |
| `_settle_second` | `(found: _Found, record: _Record \| None, current: ManifestPageSource) -> None` | — | Decide between two pages for the same class or module. |
| `_fit` | `(current: ManifestPageSource, now: Mapping, recorded: Mapping[ManifestPageSource, Mapping \| None], before: SyncManifest \| None) -> bool` | `@staticmethod` | Whether a recorded class can be the current one, although only one of the two has the current text. |
| `_take_over` | `(path: str, found: _Found, record: _Record \| None, current: ManifestPageSource, old: _Found \| None) -> None` | — | Give the place of our page to another one. Ours stays as a former page if somebody has written on it. |
| `_tell_kept` | `(page: _Found, undecided: tuple[str, ...]) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Decisions (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1["with_unrecorded_pages (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1 --> n0
    click n0 "../modules/unrecorded_pages.md"
    click n1 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unrecorded_pages](../modules/unrecorded_pages.md) | 13 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `with_unrecorded_pages` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |

# _Search

**Location:** `src/llm_wiki_cli/services/unrecorded_pages.py:122`
**Kind:** Class
**Bases:** —
**Module:** [unrecorded_pages](../modules/unrecorded_pages.md)

## Description

Find the pages of other branches, and the current declaration of each.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(wiki_dir: Path, manifest: SyncManifest, inventory: Mapping[str, Mapping], commits: WikiCommits, layout: Layout, trace: Callable[[SyncManifest], Origins], files: Mapping[str, str])` | — | — |
| `definitions` | `(found: Declaration) -> list[ManifestPageSource]` | — | — |
| `_followed` | `(manifest: SyncManifest) -> tuple[Origins, Origins]` | — | Return the recorded declarations of the current ones, and the other way round. |
| `_is_known_to_be_gone` | `(current: ManifestPageSource, origin: ManifestPageSource) -> bool` | — | Whether another side has seen the class or file of our page go, or has the current one next to it. Then a similar one is not the same. |
| `own_record` | `(path: str) -> _Record \| None` | — | Return what our manifest has recorded about the page in a file, if a merge has brought another version of it. |
| `continued` | `(record: _Record) -> ManifestPageSource \| None` | — | Return the current declaration that continues a page of another branch. |
| `_is_next_to_it` | `(record: _Record, current: ManifestPageSource) -> bool` | — | Whether a branch has the current class next to this one, which is as before there. Then both only have the same name. |
| `other_texts` | `(pages: Mapping[str, ManifestPageSource], files: Mapping[str, str], origins: Origins, hashes: Mapping[str, str]) -> tuple[dict[str, tuple[Mapping, ...]], dict[str, tuple[WrittenTexts, ...]], frozenset[str]]` | — | Collect what any side of a merge has generated for each page or its class, also for each row of its tables. |
| `texts_of_others` | `(current: ManifestPageSource) -> Iterator[Mapping]` | — | Yield what other branches have generated for a current class or module. |
| `texts_of_sides` | `(path: str) -> Iterator[Mapping]` | — | Yield what any branch has generated for the page in a file, also if it has been about another place there. |
| `order` | `(found: _Found) -> int` | — | — |
| `names` | `() -> dict[str, ManifestPageSource]` | — | Return the names that other branches have given to the pages of current classes and modules. |
| `earlier_texts` | `(path: str) -> Iterator[Mapping]` | — | Yield what the last syncs that have written a page had generated for it. |
| `record` | `(found: _Found) -> _Record \| None` | — | Return what a branch has recorded about a page. |
| `_side_record` | `(found: _Found) -> _Record \| None` | — | Return what a side of an unfinished merge has recorded about a page. |
| `_records_of` | `(path: str) -> list[_Record]` | — | Return what both sides of a merge have recorded about the page in a file, first the side whose version it is. |
| `earlier` | `(base: str \| None, current: ManifestPageSource, *recorded: ManifestPageSource \| None) -> tuple[str, ManifestPageSource] \| None` | — | Return the page of a class or module before the two branches, where it can have had another name or place. |
| `page` | `(path: str, owner: ManifestPageSource) -> _Found \| None` | — | Return a page of the wiki as one of this class or module. |
| `_is_ours` | `(found: _Found, owners: set[ManifestPageSource]) -> bool` | — | Whether a page still belongs to its recorded owner, although it has changed. |
| `pages` | `(hashes: Mapping[str, str]) -> Iterator[_Found]` | — | — |
| `_is_from_hidden_merge` | `(found: _Found) -> bool` | — | Whether a page has probably come with a merge whose commits a shallow clone lacks. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Search (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1["_Records.__init__ (src/llm_wiki_cli/services/unrecorded_pages.py)"]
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
| [unrecorded_pages](../modules/unrecorded_pages.md) | 21 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Records.__init__` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `with_unrecorded_pages` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |

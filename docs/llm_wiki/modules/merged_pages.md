# merged_pages Module

**Path:** `src/llm_wiki_cli/services/merged_pages.py`

## Description

The files of a wiki as all sides of its merges have them.

Git merges a page line by line, and it looks for renamed files by their
similarity. So it can put a text on the page of another class, or remove a page
that the merged source still needs. Somebody can also have taken all conflicted
files, or the whole wiki, from one side. The commits still have all complete
versions. This module lays them out side by side, and a sync then gives each
text to its class or file. What a person has edited since the merge stays, and
the texts of a side that has not reached the edited page come to it.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `shown_semantics` |
| `.described_pages` | `FORMER`, `TABLES`, `Declaration`, `declaration`, `page_declaration`, `page_scope`, `page_text`, `recorded_texts` |
| `.merge_conflicts` | `WHOLE_PAGE`, `Key`, `Versions`, `has_open_conflict`, `has_own_line`, `has_text`, `known_texts`, `own_texts`, `versions` |
| `.page_custody` | `are_unrelated`, `continued_definitions` |
| `.unfinished_merges` | `Branch`, `Merge` |
| `.wiki_commits` | `Edit`, `WikiCommits`, `is_same_text` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Iterable`, `Mapping`, `Set` |
| `dataclasses` | `dataclass`, `field` |
| `functools` | `cached_property` |
| `itertools` | `count` |
| `llm_wiki_engine.source_selection` | `SourceSelectionError`, `SourceSelectionPolicy`, `path_is_selected` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `pathlib` | `Path` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/merged_pages.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/merged_pages.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (5) |
| Outbound | `src` (9) |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Source](../entities/Source.md) | 40 | — | The source files in the work tree, and which of them a sync reads. |
| [Origin](../entities/merged_pages_Origin.md) | 79 | — | The page that a file of the wiki has, as a commit has recorded it. |
| [Dropped](../entities/Dropped.md) | 90 | — | Texts that are not in the wiki any more, because somebody has chosen another version. |
| [Layout](../entities/merged_pages_Layout.md) | 101 | — | What a wiki needs so that it has the versions of all sides. |
| [Version](../entities/merged_pages_Version.md) | 149 | — | The page of a class or module as one side has it. |
| [Page](../entities/Page.md) | 192 | — | The page of one class or module on all sides that have it, in the order in which a sync adds them. |
| [Side](../entities/Side.md) | 253 | — | The pages of one side. |
| [Sides](../entities/Sides.md) | 305 | — | The pages of all branches that a sync has to combine. |
| [_Placement](../entities/Placement.md) | 527 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `lay_out_pages` | `(sides: Sides, source: Source, layout: Layout) -> None` | — | Give each side its own version of every class and module page. |
| `_free_name` | `(path: str, taken: Set[str]) -> str` | — | — |
| `_lines` | `(data: bytes \| None) -> frozenset[str]` | — | Return the lines of a page. If it has conflicts, both versions count. |
| `page_before` | `(path: str, state: SyncManifest, owner: ManifestPageSource, before: SyncManifest) -> str \| None` | — | Return the page from before the two branches that one of them continues with this name, unless it is a new one. |
| `_definitions` | `(source_root: Path, found: Declaration) -> int` | — | — |

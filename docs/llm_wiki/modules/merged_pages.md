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
| `.merge_conflicts` | `Key`, `Versions`, `has_open_conflict`, `has_own_line`, `has_text`, `known_texts`, `own_texts`, `versions` |
| `.page_custody` | `are_unrelated`, `continued_definitions` |
| `.unfinished_merges` | `Branch`, `Merge` |
| `.wiki_commits` | `Edit`, `WikiCommits`, `is_same_text` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `functools` | `cached_property` |
| `itertools` | `count` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `pathlib` | `Path` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/bootstrap_runtime.py"]
    n1["src/llm_wiki_cli/services/described_pages.py"]
    n2["src/llm_wiki_cli/services/merge_conflicts.py"]
    n3["src/llm_wiki_cli/services/merged_pages.py"]
    n4["src/llm_wiki_cli/services/page_custody.py"]
    n5["src/llm_wiki_cli/services/sync_runtime.py"]
    n6["src/llm_wiki_cli/services/unfinished_merges.py"]
    n7["src/llm_wiki_cli/services/unrecorded_pages.py"]
    n8["src/llm_wiki_cli/services/wiki_commits.py"]
    n9["src/llm_wiki_cli/services/wiki_merge.py"]
    n10["src/llm_wiki_engine/sync_manifest.py"]
    n11["src/llm_wiki_engine/validation.py"]
    n0 --> n10
    n0 --> n11
    n1 --> n0
    n1 --> n10
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n6
    n3 --> n8
    n3 --> n10
    n3 --> n11
    n4 --> n10
    n4 --> n11
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n6 --> n8
    n6 --> n10
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n8
    n7 --> n10
    n7 --> n11
    n8 --> n2
    n8 --> n6
    n8 --> n10
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n6
    n9 --> n8
    n9 --> n10
    n10 --> n11
    click n0 "../modules/bootstrap_runtime.md"
    click n1 "../modules/described_pages.md"
    click n2 "../modules/merge_conflicts.md"
    click n3 "../modules/merged_pages.md"
    click n4 "../modules/page_custody.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/unfinished_merges.md"
    click n7 "../modules/unrecorded_pages.md"
    click n8 "../modules/wiki_commits.md"
    click n9 "../modules/wiki_merge.md"
    click n10 "../modules/sync_manifest.md"
    click n11 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [unrecorded_pages](../modules/unrecorded_pages.md) |
| Inbound | [wiki_merge](../modules/wiki_merge.md) |
| Outbound | [bootstrap_runtime](../modules/bootstrap_runtime.md) |
| Outbound | [described_pages](../modules/described_pages.md) |
| Outbound | [merge_conflicts](../modules/merge_conflicts.md) |
| Outbound | [page_custody](../modules/page_custody.md) |
| Outbound | [unfinished_merges](../modules/unfinished_merges.md) |
| Outbound | [wiki_commits](../modules/wiki_commits.md) |
| Outbound | [sync_manifest](../modules/sync_manifest.md) |
| Outbound | [validation](../modules/validation.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Origin](../entities/merged_pages_Origin.md) | 40 | — | The page that a file of the wiki has, as a commit has recorded it. |
| [Dropped](../entities/Dropped.md) | 51 | — | Texts that are not in the wiki any more, because somebody has chosen another version. |
| [Layout](../entities/merged_pages_Layout.md) | 61 | — | What a wiki needs so that it has the versions of all sides. |
| [Version](../entities/Version.md) | 75 | — | The page of a class or module as one side has it. |
| [Page](../entities/Page.md) | 118 | — | The page of one class or module on all sides that have it, in the order in which a sync adds them. |
| [Side](../entities/Side.md) | 173 | — | The pages of one side. |
| [Sides](../entities/Sides.md) | 217 | — | The pages of all branches that a sync has to combine. |
| [_Placement](../entities/Placement.md) | 417 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `lay_out_pages` | `(sides: Sides, source_root: Path, layout: Layout) -> None` | — | Give each side its own version of every class and module page. |
| `_lines` | `(data: bytes \| None) -> frozenset[str]` | — | Return the lines of a page. If it has conflicts, both versions count. |
| `page_before` | `(path: str, state: SyncManifest, owner: ManifestPageSource, before: SyncManifest) -> str \| None` | — | Return the page from before the two branches that one of them continues with this name, unless it is a new one. |
| `_definitions` | `(source_root: Path, found: Declaration) -> int` | — | — |

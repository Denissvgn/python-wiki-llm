# merged_surfaces Module

**Path:** `src/llm_wiki_cli/services/merged_surfaces.py`

## Description

Flow and workflow pages that a merge has brought from another branch.

The index that stays after a merge only names the pages of its own branch. A
sync leaves a page alone if it does not know whose it is, and stops if the name
of a workflow page depends on that. A workflow page has the name of its
function. If functions in several files share a name, each of their pages gets a
longer one that also stands for the file. So a branch that adds the second
function also gives the page of the first one another name.

## Imports

| Source | Symbols |
|--------|---------|
| `.described_pages` | `page_text` |
| `.merge_conflicts` | `Versions`, `combine_section`, `has_open_conflict`, `has_text` |
| `.merged_pages` | `Dropped`, `Layout`, `Sides`, `Source` |
| `.wiki_commits` | `WikiCommits` |
| `.workflow_migration` | `continues_page`, `has_generated_surface_shape`, `has_neutral_generated_behavior` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Mapping`, `Set` |
| `dataclasses` | `dataclass`, `replace` |
| `json` | `json` |
| `llm_wiki_engine.markdown_sections` | `exact_section_body` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME` |
| `pathlib` | `Path` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/described_pages.py"]
    n1["src/llm_wiki_cli/services/merge_conflicts.py"]
    n2["src/llm_wiki_cli/services/merged_pages.py"]
    n3["src/llm_wiki_cli/services/merged_surfaces.py"]
    n4["src/llm_wiki_cli/services/sync_runtime.py"]
    n5["src/llm_wiki_cli/services/wiki_commits.py"]
    n6["src/llm_wiki_cli/services/wiki_merge.py"]
    n7["src/llm_wiki_cli/services/workflow_migration.py"]
    n8["src/llm_wiki_engine/markdown_sections.py"]
    n9["src/llm_wiki_engine/validation.py"]
    n10["src/llm_wiki_engine/wiki_surface.py"]
    n11["src/llm_wiki_engine/wiki_surface_index.py"]
    n0 --> n8
    n1 --> n8
    n2 --> n0
    n2 --> n1
    n2 --> n5
    n2 --> n9
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n3 --> n11
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n4 --> n11
    n5 --> n0
    n5 --> n1
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n10 --> n9
    n11 --> n9
    n11 --> n10
    click n0 "../modules/described_pages.md"
    click n1 "../modules/merge_conflicts.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/merged_surfaces.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/wiki_commits.md"
    click n6 "../modules/wiki_merge.md"
    click n7 "../modules/workflow_migration.md"
    click n8 "../modules/markdown_sections.md"
    click n9 "../modules/validation.md"
    click n10 "../modules/wiki_surface.md"
    click n11 "../modules/wiki_surface_index.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [wiki_merge](../modules/wiki_merge.md) |
| Outbound | [described_pages](../modules/described_pages.md) |
| Outbound | [merge_conflicts](../modules/merge_conflicts.md) |
| Outbound | [merged_pages](../modules/merged_pages.md) |
| Outbound | [wiki_commits](../modules/wiki_commits.md) |
| Outbound | [workflow_migration](../modules/workflow_migration.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [validation](../modules/validation.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |
| Outbound | [wiki_surface_index](../modules/wiki_surface_index.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Page](../entities/merged_surfaces_Page.md) | 39 | — | A flow or workflow page, as far as this module has to know it. |
| [_Version](../entities/merged_surfaces_Version.md) | 60 | — | A flow or workflow page as the index of a branch has it. |
| [WorkflowWriters](../entities/WorkflowWriters.md) | 89 | — | Find the branches that write about the function that a workflow page describes now. |
| [MergedSurfaces](../entities/MergedSurfaces.md) | 119 | — | Tell the sync about the pages that only the index of another branch names, and keep the texts of all branches. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `is_about_another_function` | `(version: str, page: str, source: Source \| None, files: tuple[str \| None, str \| None] = (None, None)) -> bool` | — | Whether a text on one version of a workflow page does not belong on the ``page``, although both have one name. |
| `_generated` | `(page: str) -> str` | — | Return what a sync has written on a flow or workflow page, apart from its title. |
| `name_lost_texts` | `(commits: WikiCommits, layout: Layout, is_preview: bool = False) -> None` | — | Name what a branch has written about a function that is not on its page after the sync. |
| `_has_words` | `(page: str, text: str) -> bool` | — | Whether a page has a text. A link in it can lead to a page that has another name now. |
| `_page_of_function` | `(commits: WikiCommits, dropped: Dropped, pages: Mapping[str, str]) -> str \| None` | — | Return the page that the function of a text has now. |
| `_read` | `(commits: WikiCommits, name: str) -> bytes \| None` | — | Return a file of the wiki as it is now, after the sync. |
| `_short` | `(path: str) -> str` | — | Return the name that the workflow pages of all functions with one name share. |
| `_sources` | `(index: bytes \| None) -> dict[str, str]` | — | Return the flow and workflow pages in an index, each with the file of its function. |

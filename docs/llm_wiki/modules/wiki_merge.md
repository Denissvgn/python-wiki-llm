# wiki_merge Module

**Path:** `src/llm_wiki_cli/services/wiki_merge.py`

## Description

Resolve what a merge leaves in a wiki.

The index files belong together, so all of them come from one side. On the
pages, the texts of people from both sides are kept. A sync then does the rest.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `GENERATED_NOTES`, `build_entity_occurrence_page_map`, `build_module_page_map`, `shown_semantics` |
| `.described_pages` | `FORMER`, `TABLES`, `Declaration`, `described_declaration`, `generated_page`, `page_declaration`, `page_scope`, `page_text`, `recorded_texts` |
| `.merge_conflicts` | `WHOLE_PAGE`, `Combined`, `Key`, `Losses`, `Versions`, `combine_described`, `combine_index`, `combine_log`, `combine_section`, `combine_whole`, `has_open_conflict`, `has_own_line`, `has_stray_mark`, `has_text`, `known_texts`, `own_texts`, `versions` |
| `.merged_pages` | `FOLDERS`, `Dropped`, `Layout`, `Side`, `Sides`, `Source`, `lay_out_pages` |
| `.merged_surfaces` | `MergedSurfaces`, `WorkflowWriters` |
| `.unfinished_merges` | `Branch` |
| `.wiki_commits` | `Edit`, `WikiCommits`, `is_same_text`, `state_files` |
| `.workflow_migration` | `has_generated_surface_shape`, `has_neutral_generated_behavior` |
| `__future__` | `annotations` |
| `collections.abc` | `Callable`, `Collection`, `Iterable`, `Iterator`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `functools` | `cached_property` |
| `json` | `json` |
| `llm_wiki_engine.knowledge_evidence` | `sha256_bytes` |
| `llm_wiki_engine.knowledge_governance` | `GovernanceError`, `GovernanceLedger` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.markdown_sections` | `exact_section_body`, `index_custom_sections` |
| `llm_wiki_engine.source_retirement` | `historical_entity_semantics` |
| `llm_wiki_engine.source_selection` | `resolve_source_selection` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME`, `ManifestPageSource`, `SyncManifest`, `generated_semantics_for_file` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |
| `pathlib` | `Path` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/wiki_merge.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/wiki_merge.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (2) |
| Outbound | `src` (17) |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [KeptState](../entities/KeptState.md) | 46 | — | The complete state of one side, with the files that the wiki lacks or has from the other side. |
| [Resolution](../entities/wiki_merge_Resolution.md) | 56 | — | The new text of a file, or the reason why a person has to decide. |
| [_OwnFiles](../entities/OwnFiles.md) | 144 | — | The pages in the wiki that no side has recorded for a class or module. |
| [_Merged](../entities/Merged.md) | 212 | — | A file with the changes of the sides so far. |
| [ConflictResolver](../entities/ConflictResolver.md) | 576 | — | Combine the files in conflict for the current source, as far as nobody has to decide. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `listed` | `(paths: list[str], limit: int = 5) -> str` | — | — |
| `open_source_conflicts` | `(commits: WikiCommits, src_dir: str \| Path) -> str \| None` | — | Say which source files still have conflicts. Nothing in the wiki can be decided before. |
| `state_to_keep` | `(commits: WikiCommits, hashes: Mapping[str, str]) -> KeptState \| None` | — | Choose the side whose last sync differs from the current source in the fewest files. |
| `combine_file` | `(path: str, files: Versions, page: str, chosen: Iterable[str] = (), generated: str \| None = None) -> Combined \| None` | — | Combine two versions of a file on a page, which can be a newly ``generated`` one. Return nothing if it has no place for people that a sync knows. |
| `_is_neutral` | `(kind: PageKind) -> Callable[[str], bool]` | — | — |
| `_is_default_note` | `(text: str) -> bool` | — | — |
| `_own_texts` | `(path: str, text: str) -> dict[str, str]` | — | Return what people have written on a page, by the names of its parts. |
| `_is_elsewhere` | `(text: str, path: str, commits: WikiCommits) -> bool` | — | Whether another page in the same folder has a text, for example because its function has a new name. |
| `_has_entry_point` | `(text: str, state: SyncManifest \| None, source_root: Path) -> bool` | — | Whether the function of a flow or workflow page still seems to be there. Otherwise, the page would only be in the way. |
| `lay_out` | `(commits: WikiCommits, source_root: Path, source_selection: str \| Path \| None = None) -> Layout` | — | Give the wiki what all branches of the unfinished merges have. |
| `_lay_out_files` | `(sides: Sides, source_root: Path, layout: Layout, misplaced: Mapping[str, str]) -> None` | — | Find what the merge has dropped from the files that belong to no class or module. |
| `_lay_out_other_files` | `(sides: Sides, layout: Layout) -> None` | — | Bring back the pictures and other files that belong to the guides of any side. Nobody can combine two versions of them. |
| `_name_unreadable_pages` | `(sides: Sides, layout: Layout) -> None` | — | Name the pages of a branch whose index nobody can read, for example because it comes from a later version of this program. |
| `_name_lost_edits` | `(sides: Sides, layout: Layout) -> None` | — | Name what somebody has written after a merge, if a later one has dropped it, or somebody has taken the wiki of a branch then. |
| `_generated_before` | `(commits: WikiCommits, path: str, edits: Iterable[Edit]) -> Iterator[Mapping[str, Any]]` | — | Yield what an earlier sync has written on a page that none of the branches has any more. |
| `_with_texts` | `(path: str, version: str, page: str) -> str \| None` | — | Put what people have written in a version of a file on another one. Return nothing for a page that only people write. |
| `_merged_file` | `(sides: Sides, path: str, edited: str \| None, own_files: _OwnFiles, without: Collection[int] = ()) -> _Merged` | — | Combine all versions of a file, or bring those to an ``edited`` one that have not reached it yet. |
| `_take_surfaces` | `(sides: Sides, layout: Layout) -> tuple[set[str], dict[str, str]]` | — | Give workflow and flow pages their right content if somebody has taken them from another name. |
| `_lay_out_ledger` | `(sides: Sides, layout: Layout) -> None` | — | Give the wiki the ledger of all sides, if it has the one of a single side. |
| `combine_ledgers` | `(ours: bytes, theirs: bytes, base: bytes \| None) -> str \| None` | — | Return a ledger with what both branches have added, unless they contradict each other. |
| `is_in_conflict` | `(data: bytes, everywhere: bool) -> bool` | — | Whether a file has conflict marks, also if only some of them are left. A picture has none. |

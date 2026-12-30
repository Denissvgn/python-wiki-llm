# unrecorded_pages Module

**Path:** `src/llm_wiki_cli/services/unrecorded_pages.py`

## Description

Pages that a merged branch has brought into a wiki.

After a merge, a wiki holds the pages of two branches, but the manifest of only
one. Each side knows its own pages exactly, so each of them is followed into the
current source on its own. A page of the other branch then continues with its
class or module, unless this has a page already.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `shown_semantics` |
| `.described_pages` | `FORMER`, `TABLES`, `Declaration`, `current_texts`, `declaration`, `described_declaration`, `page_scope`, `page_text`, `recorded_rows`, `recorded_texts`, `without_notice` |
| `.merge_conflicts` | `Combined`, `Losses`, `Versions`, `combine_described`, `has_own_text`, `known_texts` |
| `.merged_pages` | `Dropped`, `Layout`, `page_before` |
| `.page_custody` | `MergedPages`, `are_unrelated` |
| `.sync_transitions` | `_inspected_pages`, `_prior_ownership` |
| `.wiki_commits` | `EARLIER_EDITS`, `WikiCommits`, `is_about` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Callable`, `Iterable`, `Iterator`, `Mapping`, `Set` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `itertools` | `count` |
| `llm_wiki_engine.contracts` | `SECTION_OWNERSHIP_EXTENSION_KEY` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_evidence` | `sha256_bytes` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.markdown_sections` | `WrittenTexts`, `normalize_markdown` |
| `llm_wiki_engine.source_retirement` | `SOURCE_MEMBER_REMOVED_HEADER`, `retired_entity_mappings`, `retired_entity_semantics`, `with_entity_retirement_state` |
| `llm_wiki_engine.sync_manifest` | `EVIDENCE_NOT_RECORDED`, `TOMBSTONE_SOURCE_MISSING`, `TOMBSTONE_UNKNOWN_PROVENANCE`, `ManifestEvidenceBaseline`, `ManifestPageSource`, `ManifestTombstone`, `SyncManifest`, `_infer_language_from_path` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path` |
| `pathlib` | `Path` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/unrecorded_pages.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/unrecorded_pages.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (1) |
| Outbound | `src` (17) |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Found](../entities/unrecorded_pages_Found.md) | 51 | — | A page that the manifest does not know, or that belongs to something else than it says. |
| [_Record](../entities/Record.md) | 69 | — | What a merged branch has recorded about a page. |
| [_Part](../entities/Part.md) | 97 | — | What one branch has on the page of a class or module. |
| [_Search](../entities/unrecorded_pages_Search.md) | 122 | — | Find the pages of other branches, and the current declaration of each. |
| [_Records](../entities/Records.md) | 369 | — | The manifest with the pages of other branches. |
| [_Decisions](../entities/Decisions.md) | 463 | — | Give every page of another branch a place. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_in_order` | `(path: str) -> tuple[str, int, str]` | — | Sort ``Box_10`` behind ``Box_2``, as the definitions of a class are numbered. |
| `_recorded_hashes` | `(artifacts) -> Mapping[str, str]` | — | Return the hash that every page had after the last sync, also of those that belong to a person. |
| `_has_unknown_pages` | `(wiki_dir: Path, files: Iterable[str], hashes: Mapping[str, str]) -> bool` | — | Whether a page has come or changed since the last sync that does not belong to a class or module. |
| `with_unrecorded_pages` | `(wiki_dir: Path, manifest: SyncManifest, inventory: Mapping[str, Mapping], *, commits: WikiCommits, layout: Layout, trace: Callable[[SyncManifest], Origins], generate: Callable[[ManifestPageSource], str \| None], artifacts = None, leaving: Set[str] = frozenset()) -> SyncManifest` | — | Return the manifest with the pages that merged branches have brought. |

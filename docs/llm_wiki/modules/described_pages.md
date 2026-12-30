# described_pages Module

**Path:** `src/llm_wiki_cli/services/described_pages.py`

## Description

What the page of a class or module says about itself, and what a sync generates for it.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `_generate_entity_md`, `_generate_module_md`, `shown_semantics` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterator`, `Mapping`, `Sequence` |
| `functools` | `cache` |
| `llm_wiki_engine.historical_sources` | `STALE_HEADER` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.markdown_sections` | `WrittenTexts`, `normalize_markdown`, `semantic_table_key` |
| `llm_wiki_engine.source_retirement` | `SOURCE_MEMBER_REMOVED_HEADER`, `historical_entity_semantics` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest`, `generated_semantics_for_file` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/described_pages.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/described_pages.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (8) |
| Outbound | `src` (6) |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `page_text` | `(data: bytes) -> str` | — | Return the text of a page, even if some of its bytes mean nothing. |
| `without_notice` | `(text: str) -> str` | — | — |
| `described_declaration` | `(text: str, scope: str) -> Declaration \| None` | — | Return the declaration that a sync has named above the first section of a page. |
| `page_declaration` | `(path: str, data: bytes) -> Declaration \| None` | — | — |
| `declaration` | `(owner: ManifestPageSource) -> Declaration` | — | — |
| `page_scope` | `(path: str) -> str` | — | — |
| `recorded_texts` | `(manifest: SyncManifest, owner: ManifestPageSource, retired: Mapping[ManifestPageSource, Mapping] \| None = None) -> Mapping \| None` | — | Return what the last sync has generated for a class or module. |
| `repeated_rows` | `(semantics: Mapping, entity: str \| None, occurrence: int \| None) -> Iterator[tuple[str, str, list[tuple[str, ...]]]]` | — | Yield the table, the name and the texts of all rows that share a name on the page of a class or module. |
| `recorded_rows` | `(manifest: SyncManifest, owner: ManifestPageSource, retired: Mapping[ManifestPageSource, Mapping] \| None = None) -> WrittenTexts` | — | Return what the last sync has written into the tables of a class or module. |
| `rows_of_all_sides` | `(*records: WrittenTexts) -> WrittenTexts` | — | Combine what several syncs have written into a page that a merge has put together. |
| `rows_of_former_page` | `(table: str, name: str, count: int) -> Sequence[tuple[str, ...]]` | — | Take all rows for those of a sync. When a file goes away, its texts are forgotten. |
| `current_texts` | `(inventory: Mapping[str, Mapping], owner: ManifestPageSource) -> Mapping \| None` | — | Return what a sync generates for a class or module now. |
| `generated_page` | `(owner: ManifestPageSource, *, inventory: Mapping[str, dict], modules: Mapping[str, str], entities: Mapping[tuple[str, str, int], str]) -> str \| None` | — | Return the page that the current source generates for a class or module, but without the relationships of a class. |

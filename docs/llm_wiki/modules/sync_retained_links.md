# sync_retained_links Module

**Path:** `src/llm_wiki_engine/sync_retained_links.py`

## Description

Pure, ownership-scoped link repairs for retained source pages.

## Imports

| Source | Symbols |
|--------|---------|
| `.markdown_sections` | `description_table_cells`, `parse_markdown_document` |
| `.section_ownership` | `SectionOwnership`, `classify_section_ownership` |
| `.validation` | `portable_path_key` |
| `.wiki_media` | `iter_markdown_link_targets`, `iter_mermaid_click_targets`, `mask_markdown_code` |
| `.wiki_surface` | `PageKind` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterator`, `Mapping` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `urllib.parse` | `quote`, `unquote`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/sync_transitions.py"]
    n1["src/llm_wiki_cli/services/workflow_migration.py"]
    n2["src/llm_wiki_engine/markdown_sections.py"]
    n3["src/llm_wiki_engine/section_ownership.py"]
    n4["src/llm_wiki_engine/sync_retained_links.py"]
    n5["src/llm_wiki_engine/validation.py"]
    n6["src/llm_wiki_engine/wiki_media.py"]
    n7["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n0 --> n7
    n1 --> n2
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n6
    n3 --> n2
    n3 --> n5
    n3 --> n7
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n7 --> n5
    click n0 "../modules/sync_transitions.md"
    click n1 "../modules/workflow_migration.md"
    click n2 "../modules/markdown_sections.md"
    click n3 "../modules/section_ownership.md"
    click n4 "../modules/sync_retained_links.md"
    click n5 "../modules/validation.md"
    click n6 "../modules/wiki_media.md"
    click n7 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [sync_transitions](../modules/sync_transitions.md) |
| Inbound | [workflow_migration](../modules/workflow_migration.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [section_ownership](../modules/section_ownership.md) |
| Outbound | [validation](../modules/validation.md) |
| Outbound | [wiki_media](../modules/wiki_media.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_structural_cells` | `(text: str) -> Iterator[tuple[int, int]]` | — | Locate structural cells without reformatting mixed table rows. |
| `_new_destination` | `(target: str, relative: str, moves: Mapping[str, str]) -> str \| None` | — | — |
| `_rewrite_region` | `(text: str, relative: str, moves: Mapping[str, str], *, mermaid: bool) -> str` | — | — |
| `repair_retained_page_links` | `(text: str, relative: str, kind: PageKind, moves: Mapping[str, str]) -> str` | — | Apply each old-to-final mapping once, only to generated structure. |

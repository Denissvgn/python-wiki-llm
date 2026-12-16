# drift_comparison Module

**Path:** `src/llm_wiki_cli/services/drift_comparison.py`

## Description

Read-only comparison of trusted renderings with observed Markdown.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `dataclass`, `replace` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json` |
| `llm_wiki_engine.markdown_sections` | `GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING`, `GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING`, `MarkdownSection`, `MarkdownSectionDocument`, `TableDescriptionCell`, `format_table_row`, `is_placeholder_description`, `is_table_separator`, `mixed_table_projection`, `parse_markdown_document`, `split_table_row` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `classify_section_ownership` |
| `llm_wiki_engine.wiki_media` | `mask_fenced_code_blocks`, `mask_markdown_code` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |
| `markdown_it` | `MarkdownIt` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_comparison.py"]
    n1["src/llm_wiki_cli/services/drift_content.py"]
    n2["src/llm_wiki_engine/knowledge_evidence.py"]
    n3["src/llm_wiki_engine/markdown_sections.py"]
    n4["src/llm_wiki_engine/section_ownership.py"]
    n5["src/llm_wiki_engine/wiki_media.py"]
    n6["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n0
    n1 --> n6
    n3 --> n2
    n4 --> n2
    n4 --> n3
    n4 --> n6
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/knowledge_evidence.md"
    click n3 "../modules/markdown_sections.md"
    click n4 "../modules/section_ownership.md"
    click n5 "../modules/wiki_media.md"
    click n6 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_content](../modules/drift_content.md) |
| Outbound | [knowledge_evidence](../modules/knowledge_evidence.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [section_ownership](../modules/section_ownership.md) |
| Outbound | [wiki_media](../modules/wiki_media.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_RowDelta](../entities/RowDelta.md) | 29 | — | — |
| [SectionDifference](../entities/SectionDifference.md) | 46 | — | — |
| [PageComparison](../entities/PageComparison.md) | 59 | — | — |
| [_ComparedSection](../entities/ComparedSection.md) | 65 | — | — |
| [_ComparedPage](../entities/ComparedPage.md) | 72 | — | — |
| [_RetiredEntry](../entities/RetiredEntry.md) | 239 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_comparison_header` | `(document: MarkdownSectionDocument, kind: PageKind) -> str` | — | — |
| `_comparison_row` | `(kind: PageKind, title: str, headers: list[str], row: list[str]) -> str` | — | Mask only source coordinates in their rendered fields, never literals. |
| `_comparison_section` | `(section: MarkdownSection, text: str, kind: PageKind, mixed: bool, gaps: set[str]) -> _ComparedSection` | — | — |
| `_comparison_attribution` | `(reference: _ComparedSection \| None, present: _ComparedSection, gaps: set[str]) -> None` | — | — |
| `_comparison_page` | `(markdown: str, kind: PageKind, locator: str, excluded: frozenset[str], gaps: set[str]) -> _ComparedPage` | — | — |
| `_comparison_tables` | `(markdown: str) -> dict[int, list[tuple[int, list[str]]]]` | — | Read GFM table rows and their source positions without rendering inline markup. |
| `_comparison_entries` | `(kind: PageKind, section: MarkdownSection, schemas: dict[str, tuple[str, bool] \| None], *, custom_gaps: set[str] \| None = None) -> list[_RetiredEntry]` | — | Bind each row to its column names and the source heading's cell policy. |
| `_row_delta` | `(kind: PageKind, expected: MarkdownSection, actual: MarkdownSection \| None) -> _RowDelta \| None` | — | Prove that only the rows differ, retaining the table and list positions. |
| `_comparison_retired` | `(kind: PageKind, prior: _ComparedPage, baseline: _ComparedPage \| None, target: _ComparedPage, observed: _ComparedPage, gaps: set[str]) -> list[SectionDifference]` | — | Match retired entries, including debt from the verified base wiki. |
| `compare_page` | `(*, kind: PageKind, locator: str, expected: str, actual: str \| None, excluded_headings: frozenset[str] = frozenset(), previous: str \| None = None, previous_actual: str \| None = None) -> PageComparison` | — | Compare two renderings without consulting the filesystem or manifests. |

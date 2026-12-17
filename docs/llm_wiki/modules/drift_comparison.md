# drift_comparison Module

**Path:** `src/llm_wiki_cli/services/drift_comparison.py`

## Description

Read-only comparison of trusted renderings with observed Markdown.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `bisect` | `bisect_left`, `bisect_right` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass`, `replace` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json` |
| `llm_wiki_engine.markdown_sections` | `GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING`, `GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING`, `MarkdownSection`, `MarkdownSectionDocument`, `TableDescriptionCell`, `format_table_row`, `is_placeholder_description`, `is_table_separator`, `mixed_table_projection`, `parse_markdown_document`, `split_table_row` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `classify_section_ownership` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_media` | `mask_markdown_code` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |
| `markdown_it` | `MarkdownIt`, `MarkdownIt` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `urllib.parse` | `unquote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_comparison.py"]
    n1["src/llm_wiki_cli/services/drift_content.py"]
    n2["src/llm_wiki_cli/services/drift_view_projection.py"]
    n3["src/llm_wiki_engine/knowledge_evidence.py"]
    n4["src/llm_wiki_engine/markdown_sections.py"]
    n5["src/llm_wiki_engine/section_ownership.py"]
    n6["src/llm_wiki_engine/validation.py"]
    n7["src/llm_wiki_engine/wiki_media.py"]
    n8["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n1 --> n0
    n1 --> n2
    n1 --> n6
    n1 --> n8
    n2 --> n0
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n8
    n3 --> n6
    n4 --> n3
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n8
    n8 --> n6
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_view_projection.md"
    click n3 "../modules/knowledge_evidence.md"
    click n4 "../modules/markdown_sections.md"
    click n5 "../modules/section_ownership.md"
    click n6 "../modules/validation.md"
    click n7 "../modules/wiki_media.md"
    click n8 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_content](../modules/drift_content.md) |
| Inbound | [drift_view_projection](../modules/drift_view_projection.md) |
| Outbound | [knowledge_evidence](../modules/knowledge_evidence.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [section_ownership](../modules/section_ownership.md) |
| Outbound | [validation](../modules/validation.md) |
| Outbound | [wiki_media](../modules/wiki_media.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_RowDelta](../entities/RowDelta.md) | 34 | — | — |
| [SectionDifference](../entities/SectionDifference.md) | 51 | — | — |
| [PageComparison](../entities/PageComparison.md) | 65 | — | — |
| [_ComparedSection](../entities/ComparedSection.md) | 71 | — | — |
| [_CustomBlock](../entities/CustomBlock.md) | 79 | — | — |
| [_ComparedPage](../entities/ComparedPage.md) | 86 | — | — |
| [_RetiredEntry](../entities/RetiredEntry.md) | 273 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_comparison_header` | `(document: MarkdownSectionDocument, kind: PageKind) -> str` | — | — |
| `_comparison_row` | `(kind: PageKind, title: str, headers: list[str], row: list[str]) -> str` | — | Mask only source coordinates in their rendered fields, never literals. |
| `_comparison_section` | `(section: MarkdownSection, text: str, kind: PageKind, mixed: bool, gaps: set[str]) -> _ComparedSection` | — | — |
| `_comparison_attribution` | `(reference: _ComparedSection \| None, present: _ComparedSection, gaps: set[str]) -> None` | — | — |
| `infrastructure_adapter_headings` | `(rendered: str) -> frozenset[str]` | — | Only an independently rendered source can establish adapter ownership. |
| `_comparison_page` | `(markdown: str, kind: PageKind, locator: str, excluded: frozenset[str], gaps: set[str], adapter: frozenset[str] = frozenset()) -> _ComparedPage` | — | — |
| `_comparison_links` | `(document: MarkdownSectionDocument) -> dict[int, list[_RetiredEntry]]` | — | Resolve references globally and group by body offset, zero for the intro. |
| `_comparison_tables` | `(markdown: str) -> dict[int, list[tuple[int, list[str]]]]` | — | Read GFM table rows and their source positions without rendering inline markup. |
| `_comparison_entries` | `(kind: PageKind, compared: _ComparedSection \| _CustomBlock, schemas: dict[str, tuple[str, bool] \| None], *, custom_gaps: set[str] \| None = None) -> list[_RetiredEntry]` | — | Bind each row to its column names and the source heading's cell policy. |
| `_row_delta` | `(kind: PageKind, expected: _ComparedSection, actual: _ComparedSection \| None) -> _RowDelta \| None` | — | Prove that only the rows differ, retaining the table and list positions. |
| `_comparison_retired` | `(kind: PageKind, prior: _ComparedPage, baseline: _ComparedPage \| None, target: _ComparedPage, observed: _ComparedPage, gaps: set[str]) -> list[SectionDifference]` | — | Match retired entries, including debt from the verified base wiki. |
| `_index_row_differences` | `(reference: _ComparedSection \| None, present: _ComparedSection \| None, omitted: frozenset[str], gaps: set[str]) -> list[SectionDifference]` | — | Compare the known portion of one index section on a stable row identity. |
| `compare_page` | `(*, kind: PageKind, locator: str, expected: str, actual: str \| None, excluded_headings: frozenset[str] = frozenset(), previous: str \| None = None, previous_actual: str \| None = None, index_rows: Mapping[str, frozenset[str]] \| None = None) -> PageComparison` | — | Compare two renderings without consulting the filesystem or manifests. |

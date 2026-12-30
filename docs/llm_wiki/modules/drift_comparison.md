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
| `collections.abc` | `Iterable`, `Mapping`, `Set` |
| `dataclasses` | `dataclass`, `replace` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json` |
| `llm_wiki_engine.markdown_sections` | `GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING`, `GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING`, `DescribedPage`, `MarkdownSection`, `MarkdownSectionDocument`, `TableDescriptionCell`, `WrittenTexts`, `close_open_block`, `describe_new_page`, `describe_page`, `description_parts`, `format_table_row`, `is_generated_index_section`, `is_generated_section`, `is_placeholder_description`, `is_table_separator`, `mixed_table_projection`, `pair_table_rows`, `parse_markdown_document`, `rows_by_name`, `semantic_table_key`, `split_table_row`, `written_rows` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `classify_section_ownership`, `merge_entity_semantics`, `merge_module_semantics`, `source_page_header` |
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
    n2["src/llm_wiki_engine/knowledge_evidence.py"]
    n3["src/llm_wiki_engine/markdown_sections.py"]
    n4["src/llm_wiki_engine/section_ownership.py"]
    n5["src/llm_wiki_engine/validation.py"]
    n6["src/llm_wiki_engine/wiki_media.py"]
    n7["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n5
    n1 --> n7
    n2 --> n5
    n3 --> n2
    n3 --> n6
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n7
    n7 --> n5
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/knowledge_evidence.md"
    click n3 "../modules/markdown_sections.md"
    click n4 "../modules/section_ownership.md"
    click n5 "../modules/validation.md"
    click n6 "../modules/wiki_media.md"
    click n7 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_content](../modules/drift_content.md) |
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
| [_RowDelta](../entities/RowDelta.md) | 49 | — | — |
| [SectionDifference](../entities/SectionDifference.md) | 66 | — | — |
| [PageComparison](../entities/PageComparison.md) | 80 | — | — |
| [_ComparedSection](../entities/ComparedSection.md) | 86 | — | — |
| [_CustomBlock](../entities/CustomBlock.md) | 95 | — | — |
| [Docstrings](../entities/Docstrings.md) | 102 | — | What the Description of a source page can show, apart from hand-written text. |
| [_Description](../entities/Description.md) | 118 | — | Where a page shows its docstring or an edited version of it. |
| [_ComparedPage](../entities/ComparedPage.md) | 135 | — | — |
| [_RetiredEntry](../entities/RetiredEntry.md) | 401 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_comparison_header` | `(document: MarkdownSectionDocument, kind: PageKind) -> str` | — | — |
| `_comparison_row` | `(kind: PageKind, title: str, headers: list[str], row: list[str]) -> str` | — | Mask only source coordinates in their rendered fields, never literals. |
| `_comparison_section` | `(section: MarkdownSection, text: str, kind: PageKind, mixed: bool) -> _ComparedSection` | — | — |
| `described_row` | `(name: str, description: str) -> tuple[str, str]` | — | Identify a Description cell by its row and text, as rendered or as recorded. |
| `_described_rows` | `(page: _ComparedPage) -> set[tuple[str, str]]` | — | — |
| `described_rows` | `(kind: PageKind, markdown: str, docstring: str \| None = None) -> set[tuple[str, str]]` | — | Return the Description cells of one generated source page. |
| `_set_own_sections_apart` | `(kind: PageKind, page: _ComparedPage, needed: Mapping[str, list[_ComparedSection]], damaged: bool) -> _ComparedPage` | — | Treat a section as custom if a person has given it the title of a generated one. |
| `_structure` | `(section: _ComparedSection) -> str` | — | Identify the text of a section without its title and the descriptions in its table. |
| `_edited` | `(name: str, description: str, generated: Set[tuple[str, str]]) -> bool` | — | Decide whether a person may have written a Description cell. |
| `_rows_that_go` | `(observed: _ComparedPage, target: _ComparedPage, written: WrittenTexts \| None) -> Iterable[TableDescriptionCell]` | — | Yield the rows of a page that do not continue when a sync repairs it. |
| `_dropped_descriptions` | `(kind: PageKind, text: str, expected: str, observed: _ComparedPage, target: _ComparedPage, generated: Set[tuple[str, str]], rewritten: bool, docstrings: Docstrings, starts: Mapping[str, str]) -> set[str]` | — | Name the rows whose edited description a sync of this page loses. |
| `_comparison_page` | `(markdown: str, kind: PageKind, locator: str, excluded: frozenset[str], gaps: set[str], described: _Description \| None = None) -> _ComparedPage` | — | — |
| `_title_body` | `(document: MarkdownSectionDocument, title: MarkdownSection) -> str` | — | Return the text of a level-one section without the level-two sections in it. |
| `_comparison_links` | `(document: MarkdownSectionDocument) -> dict[int, list[_RetiredEntry]]` | — | Resolve references globally and group by body offset, zero for the intro. |
| `_comparison_tables` | `(markdown: str) -> dict[int, list[tuple[int, list[str]]]]` | — | Read GFM table rows and their source positions without rendering inline markup. |
| `_comparison_entries` | `(kind: PageKind, compared: _ComparedSection \| _CustomBlock, schemas: dict[str, tuple[str, bool] \| None], *, custom_gaps: set[str] \| None = None, generated: Set[tuple[str, str]] \| None = None) -> list[_RetiredEntry]` | — | Bind each row to its column names and the source heading's cell policy. |
| `_row_delta` | `(kind: PageKind, expected: _ComparedSection, actual: _ComparedSection \| None) -> _RowDelta \| None` | — | Prove that only the rows differ, retaining the table and list positions. |
| `_comparison_retired` | `(kind: PageKind, prior: _ComparedPage, baseline: _ComparedPage \| None, target: _ComparedPage, observed: _ComparedPage, generated: Set[tuple[str, str]], gaps: set[str]) -> list[SectionDifference]` | — | Match retired entries, including debt from the verified base wiki. |
| `_index_row_differences` | `(reference: _ComparedSection \| None, present: _ComparedSection \| None, omitted: frozenset[str], gaps: set[str]) -> list[SectionDifference]` | — | Compare the known portion of one index section on a stable row identity. |
| `compare_page` | `(*, kind: PageKind, locator: str, expected: str, actual: str \| None, excluded_headings: frozenset[str] = frozenset(), previous: str \| None = None, previous_actual: str \| None = None, index_rows: Mapping[str, frozenset[str]] \| None = None, recorded: Set[tuple[str, str]] = frozenset(), rewritten: bool = False, carried: str \| None = None, docstrings: Docstrings = Docstrings()) -> PageComparison` | — | Compare two renderings without consulting the filesystem or manifests. |

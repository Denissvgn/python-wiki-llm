# markdown_sections Module

**Path:** `src/llm_wiki_engine/markdown_sections.py`

## Description

Deterministic Markdown section parsing and legacy sync splice helpers.

The hierarchy parser in this module is deliberately small.  It recognizes ATX
headings and the code/frontmatter constructs that can make heading-looking
lines non-structural, but it is not intended to be a complete CommonMark
parser.  All parsing and hashing is pure over the supplied strings.

The helpers at the end of the module serve the sync command.  They keep its
historical first-match and duplicate-table-row behavior.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_evidence` | `hash_json`, `sha256_bytes` |
| `.wiki_media` | `mask_fenced_code_blocks` |
| `__future__` | `annotations` |
| `bisect` | `bisect_right` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Collection`, `Mapping`, `Sequence` |
| `dataclasses` | `dataclass`, `replace` |
| `re` | `re` |
| `typing` | `Callable`, `Iterable` |
| `urllib.parse` | `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/markdown_sections.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/markdown_sections.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (33) |
| Outbound | `src` (2) |

> All 35 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [MarkdownSection](../entities/MarkdownSection.md) | Class | 154 | — | One ATX heading and its exact normalized section extent. |
| [MarkdownSectionDocument](../entities/MarkdownSectionDocument.md) | Class | 224 | — | Normalized Markdown plus its ordered hierarchy commitment. |
| [TableDescriptionCell](../entities/TableDescriptionCell.md) | Class | 245 | — | One table Description cell without lossy duplicate-key collapse. |
| [MixedTableProjection](../entities/MixedTableProjection.md) | Class | 257 | — | Separate structural and semantic commitments for one mixed section. |
| [_HeadingCandidate](../entities/HeadingCandidate.md) | Class | 268 | — | — |
| [WrittenTexts](../entities/WrittenTexts.md) | Type alias | 682 | `Callable[[str, str, int], Sequence[tuple[str, ...]]]` | — |
| [WrittenRow](../entities/WrittenRow.md) | Class | 686 | — | A table row together with the forms of the text that a sync has written into it. |
| [DescribedPage](../entities/DescribedPage.md) | Class | 1058 | — | A module or entity page, divided at its Description. |
| [_IndexSection](../entities/IndexSection.md) | Class | 1380 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `normalize_markdown` | `(text: str) -> str` | — | Return *text* with CRLF and lone CR normalized to LF. |
| `_line_content` | `(line: str) -> str` | — | — |
| `_markdown_lines` | `(markdown: str, *, keepends: bool = False) -> list[str]` | — | Split CommonMark lines without treating Unicode content as line breaks. |
| `_frontmatter_extent` | `(lines: list[str]) -> int` | — | Return the number of leading frontmatter lines to mask. |
| `_atx_heading` | `(line: str) -> tuple[int, str] \| None` | — | — |
| `_iter_structural_headings` | `(markdown: str) -> Iterable[tuple[int, str, int, int]]` | — | Yield ``(level, title, start, body_start)`` outside masked constructs. |
| `section_locator` | `(page_locator: str, heading_path: Iterable[str], occurrence_path: Iterable[int]) -> str` | — | Build a deterministic locator from a page and full sibling path. |
| `parse_markdown_document` | `(markdown: str, page_locator: str) -> MarkdownSectionDocument` | — | Parse and commit one normalized Markdown document. |
| `parse_markdown_sections` | `(markdown: str, page_locator: str) -> tuple[MarkdownSection, ...]` | — | Return parsed sections in exact document order. |
| `split_table_row` | `(line: str) -> list[str]` | — | Split a pipe table row, respecting escapes and inline-code pipe runs. |
| `format_table_row` | `(cells: Iterable[str]) -> str` | — | Render already escaped Markdown table cells canonically. |
| `is_table_separator` | `(cells: list[str]) -> bool` | — | Return whether every supplied cell is a Markdown separator cell. |
| `semantic_table_key` | `(cell: str) -> str` | — | Normalize the first cell exactly as the historical sync merger does. |
| `is_placeholder_description` | `(value: str \| None) -> bool` | — | Return whether a Description cell/body is not human semantic content. |
| `should_preserve_semantic_value` | `(existing: str \| None, generated: str \| None, old_generated: str \| tuple[str, ...] \| None) -> bool` | — | Decide whether a person has written ``existing``. |
| `description_table_cells` | `(markdown: str) -> tuple[TableDescriptionCell, ...]` | — | Return first-table Description cells with duplicate occurrences intact. |
| `rows_by_name` | `(cells: Iterable[TableDescriptionCell]) -> dict[str, list[TableDescriptionCell]]` | — | Group the rows of a table by their name. |
| `written_rows` | `(cells: Sequence[TableDescriptionCell], texts: Sequence[tuple[str, ...]]) -> list[WrittenRow] \| None` | — | Return the rows with one name, or ``None`` if a sync has not written exactly these. |
| `pair_table_rows` | `(old: Iterable[WrittenRow], new: Iterable[TableDescriptionCell]) -> list[tuple[WrittenRow, TableDescriptionCell]] \| None` | — | Return the rows with one name together with those that continue them in a new table. |
| `mixed_table_projection` | `(section_markdown: str) -> MixedTableProjection` | — | Build structural/semantic projections for the first Description table. |
| `_plain_line` | `(line: str) -> str` | — | Return a line without the changes of a formatter. |
| `_is_generated` | `(title: str, lines: Iterable[str], start: str = '') -> bool` | — | Return whether a sync has written a section of a module or entity page. |
| `is_generated_section` | `(title: str, body: str) -> bool` | — | Return whether a sync has written a section of a module or entity page. |
| `_first_line` | `(lines: Iterable[str]) -> str` | — | — |
| `_block_lines` | `(lines: list[str], is_section: Callable[[str, list[str]], bool] \| None = None, lacking: Mapping[tuple[int, str], Collection[str]] \| None = None) -> set[int]` | — | Return the lines of all code blocks and HTML comments with several lines. |
| `_scan_blocks` | `(lines: Iterable[str]) -> tuple[str, list[tuple[int, int]]]` | — | Return what would close the last block, and the extent of each comment. |
| `close_open_block` | `(text: str) -> str` | — | Close a code block or an HTML comment that the text leaves open. |
| `uncover_sections` | `(markdown: str, starts: Mapping[str, str]) -> str` | — | Close each open code block or comment above a generated section. |
| `_headings` | `(lines: list[str], is_section: Callable[[str, list[str]], bool] \| None = None, lacking: Mapping[tuple[int, str], Collection[str]] \| None = None) -> list[tuple[int, int, str]]` | — | Return ``(line, level, title)`` of each heading outside code and comments. |
| `_level_two_bounds` | `(lines: list[str], heading: str, sections: Collection[str] = ()) -> list[tuple[int, int, int]]` | — | Return ``(heading, body_start, body_end)`` of each section with a title. |
| `_generated_bounds` | `(lines: list[str], heading: str) -> list[tuple[int, int, int]]` | — | Return the bounds of sections that a sync has written with this title. |
| `section_bounds` | `(lines: list[str], heading: str, sections: Collection[str] = ()) -> tuple[int, int, int] \| None` | — | Return ``(heading, body_start, body_end)`` of the first such section. |
| `_part_names` | `(headings: Iterable[tuple[int, int, str]]) -> dict[int, tuple[int, str, int]]` | — | Name the headings of level one and two by level, title and occurrence. |
| `_part_texts` | `(lines: list[str], names: Mapping[int, tuple[int, str, int]]) -> dict[tuple[int, str, int], str]` | — | — |
| `description_parts` | `(text: str) -> dict[tuple[int, str, int], str]` | — | Divide a docstring at its headings of level one and two. |
| `_describe` | `(text: str, lines: list[str], first: int, end: int, headings: Iterable[tuple[int, int, str]]) -> DescribedPage` | — | Divide a page whose description has these lines and headings. |
| `_description_line` | `(headings: Iterable[tuple[int, int, str]]) -> int \| None` | — | — |
| `_shown_docstring` | `(lines: list[str], heading: int, docstring: str \| None) -> tuple[int, list[tuple[int, int, str]]]` | — | Return the line below the docstring and its headings, or the line below |
| `describe_new_page` | `(markdown: str, docstring: str \| None = None) -> DescribedPage \| None` | — | Divide a newly generated page, or return ``None`` without a Description. |
| `describe_page` | `(markdown: str, docstring: str \| None = None, starts: Mapping[str, str] \| None = None) -> DescribedPage \| None` | — | Divide an existing page, or return ``None`` if it has no Description. |
| `trim_blank_lines` | `(lines: list[str]) -> list[str]` | — | Trim blank lines exactly as the historical sync helper does. |
| `section_body` | `(markdown: str, heading: str, sections: Collection[str] = ()) -> str \| None` | — | Return the trimmed body of the first level-two section with a title. |
| `_replace_lines` | `(lines: list[str], bounds: tuple[int, int, int], body: str) -> str` | — | — |
| `replace_section_body` | `(markdown: str, heading: str, body: str) -> str` | — | Replace the body of the first level-two section with a title. |
| `replace_generated_body` | `(existing: str, generated: str, heading: str) -> str` | — | Copy one generated section to another page. |
| `_exact_section` | `(text: str, heading: str) -> tuple[int, int] \| None` | — | Locate the first level-two section with a title, up to the next one. |
| `exact_section_body` | `(text: str, heading: str) -> str \| None` | — | Return the text that :func:`preserve_level_two_section_exact` keeps. |
| `preserve_level_two_section_exact` | `(existing: str, generated: str, heading: str) -> str` | — | Splice the first matching human-owned level-two section verbatim. |
| `_index_sections` | `(lines: list[str], generated: Collection[str] = ()) -> tuple[list[str], list[_IndexSection]]` | — | Return the text above the first section of an index, and its sections. |
| `is_generated_index_section` | `(title: str, body: Iterable[str]) -> bool` | — | Return whether a section only lists pages that a sync lists below a title. |
| `_index_custom_sections` | `(old_markdown: str, new_markdown: str) -> list[_IndexSection]` | — | Return the introduction and sections that people have added to the index. |
| `index_custom_sections` | `(markdown: str, generated: str) -> dict[str, str]` | — | Return what people have added to an index, by heading. ``generated`` is an index that a sync has written. |
| `with_index_custom_sections` | `(markdown: str, sections: Mapping[str, str]) -> str` | — | Return an index with exactly these additions of people, by heading. |
| `preserve_index_custom_sections` | `(old_markdown: str, new_markdown: str) -> str` | — | Preserve the introduction and sections that people add to the index. |
| `_description_table` | `(lines: list[str], start: int, end: int) -> tuple[list[str], dict[str, str]] \| None` | — | Return the columns and descriptions of the first table that has any. |
| `table_description_cells` | `(markdown: str, heading: str, old_descriptions: Mapping[str, str \| tuple[str, ...]] \| None = None) -> dict[str, str]` | — | Return the descriptions in the first table below a heading. |
| `preserve_table_description_cells` | `(markdown: str, heading: str, descriptions: dict[str, str], old_descriptions: Mapping[str, str \| tuple[str, ...]] \| None = None, *, should_preserve: Callable[[str \| None, str \| None, str \| tuple[str, ...] \| None], bool] \| None = None) -> tuple[str, int]` | — | Restore historical semantic cells without changing duplicate handling. |

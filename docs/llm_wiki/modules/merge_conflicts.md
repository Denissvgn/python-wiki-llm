# merge_conflicts Module

**Path:** `src/llm_wiki_cli/services/merge_conflicts.py`

## Description

Combine the two versions of a wiki page that a merge leaves in one file.

A sync writes the generated parts again anyway. What a person has written must
not get lost. It wins over a generated text, and the changed one stays if only
one branch has changed it. If both have, only a person can decide. The conflict
marks then stay around this text, unless the wiki already shows the decision.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `collections.abc` | `Callable`, `Iterable`, `Iterator`, `Mapping`, `Sequence` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.markdown_sections` | `DescribedPage`, `describe_page`, `description_parts`, `exact_section_body`, `format_table_row`, `index_custom_sections`, `is_generated_section`, `is_placeholder_description`, `is_table_separator`, `normalize_markdown`, `parse_markdown_document`, `preserve_level_two_section_exact`, `section_body`, `section_bounds`, `semantic_table_key`, `split_table_row`, `table_description_cells`, `with_index_custom_sections` |
| `llm_wiki_engine.section_ownership` | `replace_generated_section` |
| `llm_wiki_engine.wiki_media` | `mask_fenced_code_blocks` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/merge_conflicts.py"]
    n1["src/llm_wiki_cli/services/merged_pages.py"]
    n2["src/llm_wiki_cli/services/merged_surfaces.py"]
    n3["src/llm_wiki_cli/services/sync_runtime.py"]
    n4["src/llm_wiki_cli/services/unrecorded_pages.py"]
    n5["src/llm_wiki_cli/services/wiki_commits.py"]
    n6["src/llm_wiki_cli/services/wiki_merge.py"]
    n7["src/llm_wiki_engine/markdown_sections.py"]
    n8["src/llm_wiki_engine/section_ownership.py"]
    n9["src/llm_wiki_engine/wiki_media.py"]
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n1 --> n0
    n1 --> n5
    n2 --> n0
    n2 --> n1
    n2 --> n5
    n2 --> n7
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n5
    n4 --> n7
    n5 --> n0
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n5
    n6 --> n7
    n7 --> n9
    n8 --> n7
    click n0 "../modules/merge_conflicts.md"
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/merged_surfaces.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/unrecorded_pages.md"
    click n5 "../modules/wiki_commits.md"
    click n6 "../modules/wiki_merge.md"
    click n7 "../modules/markdown_sections.md"
    click n8 "../modules/section_ownership.md"
    click n9 "../modules/wiki_media.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [merged_pages](../modules/merged_pages.md) |
| Inbound | [merged_surfaces](../modules/merged_surfaces.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [unrecorded_pages](../modules/unrecorded_pages.md) |
| Inbound | [wiki_commits](../modules/wiki_commits.md) |
| Inbound | [wiki_merge](../modules/wiki_merge.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [section_ownership](../modules/section_ownership.md) |
| Outbound | [wiki_media](../modules/wiki_media.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Versions](../entities/Versions.md) | 32 | — | A file as each branch has it, and as it was before if that is known. |
| [Combined](../entities/Combined.md) | 45 | — | — |
| [Losses](../entities/Losses.md) | 52 | — | Follow each text to the branch that has written it, while one version after the other comes together. |
| [_Choice](../entities/Choice.md) | 175 | — | Decide about one text after the other. What somebody has ``chosen`` comes from the pages after the merges, the latest one first. |
| [_Page](../entities/merge_conflicts_Page.md) | 293 | — | The texts of people on the page of a class or module. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_divided` | `(text: str) -> Iterator[tuple[str \| None, str]]` | — | Yield each line with the part of a conflict that it belongs to. A mark belongs to none. |
| `has_open_conflict` | `(text: str, everywhere: bool = False) -> bool` | — | Whether a text contains a conflict. A page can show one as an example in a code block. |
| `has_stray_mark` | `(text: str) -> bool` | — | Whether somebody has forgotten some marks of a conflict. |
| `versions` | `(text: str, base: str \| None = None) -> Versions \| None` | — | Take a file with conflicts apart, if every one of them is complete. |
| `is_choice` | `(text: str, conflicts: str) -> bool` | — | Whether a text is what is left of a file with conflicts after somebody has taken one version of each of them, or both. |
| `_marked` | `(ours: str, theirs: str) -> str` | — | — |
| `_same` | `(left: str \| None, right: str \| None) -> bool` | — | — |
| `_decide` | `(ours: str, theirs: str, base: str \| None, is_generated: Callable[[str], bool]) -> str \| None` | — | Return what a person has written. It is empty if nobody has, and None if each branch has another text. |
| `_changed_lines` | `(version: str, base: str \| None) -> set[str]` | — | — |
| `_found_on` | `(page: str) -> set[str]` | — | Return the lines of a page, and what the cells of its tables say. |
| `has_own_line` | `(page: str, version: str, base: str \| None, others: Iterable[str]) -> bool` | — | Whether a page has something that only this version of a text has changed. None of the ``others`` has it, unlike the end of a code block. |
| `has_text` | `(page: str, version: str, base: str \| None = None) -> bool` | — | Whether a page has everything that one version of a text says. Git can have merged both versions line by line. |
| `combine_whole` | `(files: Versions, chosen: Iterable[str] = ()) -> Combined` | — | Decide between two versions of a page that only people write. |
| `combine_section` | `(files: Versions, page: str, heading: str, is_generated: Callable[[str], bool], chosen: Iterable[str] = ()) -> Combined` | — | Put the one section that people write on a page with all others. |
| `_combine_parts` | `(ours: Mapping[str, str], theirs: Mapping[str, str], base: Mapping[str, str] \| None, choose: _Choice, chosen: Sequence[Mapping[str, str]]) -> dict[str, str]` | — | Combine texts by their names. A part that only one branch has removed goes, unless the other one has changed it. |
| `combine_index` | `(files: Versions, page: str, chosen: Iterable[str] = (), generated: str \| None = None) -> Combined` | — | Keep what people of both branches have added to the index. |
| `_log_entries` | `(text: str) -> list[str]` | — | Divide a log. The first part is what comes before the heading of the first day. |
| `combine_log` | `(files: Versions) -> str` | — | Keep the entries of both logs in the order of their days. |
| `known_texts` | `(recorded: Iterable[Mapping \| None]) -> dict[str, Any]` | — | Collect all forms in which a sync has written the texts of a class or module. |
| `_own_sections` | `(text: str) -> dict[str, str]` | — | Return the sections of a page that no sync has written, by their titles. |
| `texts_on_page` | `(markdown: str, headings: tuple[str, ...]) -> dict[str, Any]` | — | Return the texts that a page of a class or module has, in the form in which a sync records its own ones. |
| `own_texts` | `(markdown: str, headings: tuple[str, ...], known: Mapping[str, Any]) -> dict[Key, str]` | — | Return what a person has written on the page of a class or module, also in sections that no sync writes. |
| `has_own_text` | `(markdown: str, headings: tuple[str, ...], known: Mapping[str, Any]) -> bool` | — | Whether a person has written on the page of a class or module. |
| `_with_cells` | `(page: str, heading: str, texts: Mapping[str, str]) -> tuple[str, set[str]]` | — | Return the page with other descriptions in a table, and the names of the rows that it has. |
| `combine_described` | `(files: Versions, page: str, generated: str \| None, headings: tuple[str, ...], known: Mapping[str, Any], chosen: Iterable[str] = ()) -> Combined \| None` | — | Put the texts of both versions on a page: the description, those in the tables and own sections. |

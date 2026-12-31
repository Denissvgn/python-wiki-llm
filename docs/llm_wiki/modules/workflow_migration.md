# workflow_migration Module

**Path:** `src/llm_wiki_cli/services/workflow_migration.py`

## Description

Read-only evidence shared by workflow planning and historical comparison.

## Imports

| Source | Symbols |
|--------|---------|
| `.extraction_service` | `_legacy_workflow_name`, `_module_name`, `_qualified_workflow_name` |
| `.publication_links` | `_line_offsets`, `_parsed_resources`, `_record_span` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Iterable`, `Iterator`, `Mapping` |
| `dataclasses` | `dataclass` |
| `html` | `unescape` |
| `html.parser` | `HTMLParser` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `sha256_digest` |
| `llm_wiki_engine.markdown_sections` | `exact_section_body`, `section_body` |
| `llm_wiki_engine.sync_retained_links` | `_new_destination` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_media` | `iter_mermaid_click_targets` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path` |
| `markdown_it` | `MarkdownIt`, `MarkdownIt` |
| `markdown_it.rules_inline` | `link` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `urllib.parse` | `quote`, `unquote`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/workflow_migration.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/workflow_migration.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (5) |
| Outbound | `src` (8) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [WorkflowDestination](../entities/WorkflowDestination.md) | 74 | — | An allocated name is never enough to prove the previous file owner. |
| [RenderedReference](../entities/RenderedReference.md) | 142 | — | — |
| [_Anchors](../entities/Anchors.md) | 151 | `HTMLParser` | Parse only raw HTML emitted by CommonMark, never the source document. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `has_neutral_generated_behavior` | `(kind: PageKind, markdown: str) -> bool` | — | Whether nobody has written about the behavior on a flow or workflow page. |
| `has_generated_surface_shape` | `(kind: PageKind, markdown: str) -> bool` | — | — |
| `recorded_workflow` | `(name: str, source: str, text: str) -> WorkflowDestination \| None` | — | Return the function of this file that the unchanged header of a page names. |
| `continues_workflow` | `(text: str, workflow: Mapping) -> bool` | — | Whether a page describes this function, whose name it has but not its file. |
| `continues_page` | `(earlier: str, page: str) -> bool` | — | Whether a page describes the function of an earlier one, which can have had another name or file. |
| `_steps` | `(text: str) -> list[str]` | — | — |
| `_most_calls_stay` | `(*versions: Iterable[object]) -> bool` | — | — |
| `_inline_anchors` | `(children)` | — | — |
| `_inline_context` | `(children, html)` | — | — |
| `rendered_workflow_references` | `(text: str, *, locate: bool = True) -> Iterator[RenderedReference]` | — | Preserve each use, including repeated labels and reference definitions. |
| `rendered_workflow_targets` | `(text: str) -> Iterator[str]` | — | — |
| `_rendered_destinations` | `(text: str) -> Iterator[tuple[int, int, str]]` | — | Return original URL spans only for actual links and Mermaid clicks. |
| `rewrite_workflow_links` | `(text: str, relative: str, moves: Mapping[str, str]) -> str` | — | Repair only rendered destinations. The planner checks leftovers. |

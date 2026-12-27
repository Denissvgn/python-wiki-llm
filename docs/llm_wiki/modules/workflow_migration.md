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
| `collections.abc` | `Iterator`, `Mapping` |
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
    n0["src/llm_wiki_cli/services/drift_history.py"]
    n1["src/llm_wiki_cli/services/drift_view_projection.py"]
    n2["src/llm_wiki_cli/services/extraction_service.py"]
    n3["src/llm_wiki_cli/services/publication_links.py"]
    n4["src/llm_wiki_cli/services/sync_runtime.py"]
    n5["src/llm_wiki_cli/services/workflow_migration.py"]
    n6["src/llm_wiki_engine/canonical_json.py"]
    n7["src/llm_wiki_engine/markdown_sections.py"]
    n8["src/llm_wiki_engine/sync_retained_links.py"]
    n9["src/llm_wiki_engine/validation.py"]
    n10["src/llm_wiki_engine/wiki_media.py"]
    n11["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n2
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n9
    n0 --> n11
    n1 --> n2
    n1 --> n5
    n1 --> n7
    n1 --> n9
    n1 --> n11
    n2 --> n9
    n2 --> n11
    n3 --> n7
    n3 --> n9
    n4 --> n2
    n4 --> n5
    n4 --> n7
    n4 --> n9
    n4 --> n11
    n5 --> n2
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n7 --> n10
    n8 --> n7
    n8 --> n9
    n8 --> n10
    n8 --> n11
    n11 --> n9
    click n0 "../modules/drift_history.md"
    click n1 "../modules/drift_view_projection.md"
    click n2 "../modules/extraction_service.md"
    click n3 "../modules/publication_links.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/workflow_migration.md"
    click n6 "../modules/canonical_json.md"
    click n7 "../modules/markdown_sections.md"
    click n8 "../modules/sync_retained_links.md"
    click n9 "../modules/validation.md"
    click n10 "../modules/wiki_media.md"
    click n11 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_history](../modules/drift_history.md) |
| Inbound | [drift_view_projection](../modules/drift_view_projection.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Outbound | [extraction_service](../modules/extraction_service.md) |
| Outbound | [publication_links](../modules/publication_links.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [sync_retained_links](../modules/sync_retained_links.md) |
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
| [WorkflowDestination](../entities/WorkflowDestination.md) | 74 | — | An allocated name is never enough to prove the previous file owner. |
| [RenderedReference](../entities/RenderedReference.md) | 122 | — | — |
| [_Anchors](../entities/Anchors.md) | 131 | `HTMLParser` | Parse only raw HTML emitted by CommonMark, never the source document. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `has_neutral_generated_behavior` | `(kind: PageKind, markdown: str) -> bool` | — | Whether nobody has written about the behavior on a flow or workflow page. |
| `has_generated_surface_shape` | `(kind: PageKind, markdown: str) -> bool` | — | — |
| `continues_workflow` | `(text: str, workflow: Mapping) -> bool` | — | Whether a page describes this function, whose name it has but not its file. |
| `_inline_anchors` | `(children)` | — | — |
| `_inline_context` | `(children, html)` | — | — |
| `rendered_workflow_references` | `(text: str, *, locate: bool = True) -> Iterator[RenderedReference]` | — | Preserve each use, including repeated labels and reference definitions. |
| `rendered_workflow_targets` | `(text: str) -> Iterator[str]` | — | — |
| `_rendered_destinations` | `(text: str) -> Iterator[tuple[int, int, str]]` | — | Return original URL spans only for actual links and Mermaid clicks. |
| `rewrite_workflow_links` | `(text: str, relative: str, moves: Mapping[str, str]) -> str` | — | Repair only rendered destinations. The planner checks leftovers. |

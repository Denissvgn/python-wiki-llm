# knowledge_links Module

**Path:** `src/llm_wiki_engine/knowledge_links.py`

## Description

Lossless, deterministic observations of links in canonical Markdown.

The collector is pure over already discovered wiki pages, their supplied
Markdown content, and an already evaluated set of asset paths.  It performs no
filesystem reads or source scans.  Mapping observations to persisted
``links_to`` relationships, including page hashes, belongs to the knowledge
index builder.

## Imports

| Source | Symbols |
|--------|---------|
| `.knowledge_model` | `RelationshipLocation`, `Resolution`, `TargetClass` |
| `.wiki_media` | `reference_definitions`, `normalize_markdown_link_target` |
| `__future__` | `annotations` |
| `collections.abc` | `Callable`, `Mapping`, `Sequence`, `Set` |
| `dataclasses` | `dataclass` |
| `enum` | `Enum` |
| `llm_wiki_engine.validation` | `contains_control_character`, `require_repository_relative_path` |
| `llm_wiki_engine.wiki_media` | `MarkdownLinkTarget`, `contains_uri_authority_userinfo`, `is_assets_path`, `iter_markdown_link_targets`, `iter_mermaid_click_targets`, `local_link_path`, `mask_fenced_code_blocks`, `media_type_for_path` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `WikiSurfaceError`, `WikiSurfacePage`, `canonical_path`, `mcp_uri` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `urllib.parse` | `SplitResult`, `unquote`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_history.py"]
    n1["src/llm_wiki_cli/services/historical_release.py"]
    n2["src/llm_wiki_cli/services/knowledge_generation.py"]
    n3["src/llm_wiki_cli/services/module_retirement.py"]
    n4["src/llm_wiki_cli/services/sync_runtime.py"]
    n5["src/llm_wiki_engine/knowledge_index.py"]
    n6["src/llm_wiki_engine/knowledge_links.py"]
    n7["src/llm_wiki_engine/knowledge_model.py"]
    n8["src/llm_wiki_engine/validation.py"]
    n9["src/llm_wiki_engine/wiki_media.py"]
    n10["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n6
    n0 --> n8
    n0 --> n10
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n9
    n1 --> n10
    n2 --> n3
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n10
    n3 --> n6
    n3 --> n8
    n4 --> n1
    n4 --> n3
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n10
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n10 --> n8
    click n0 "../modules/drift_history.md"
    click n1 "../modules/historical_release.md"
    click n2 "../modules/knowledge_generation.md"
    click n3 "../modules/module_retirement.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/knowledge_index.md"
    click n6 "../modules/knowledge_links.md"
    click n7 "../modules/knowledge_model.md"
    click n8 "../modules/validation.md"
    click n9 "../modules/wiki_media.md"
    click n10 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_history](../modules/drift_history.md) |
| Inbound | [historical_release](../modules/historical_release.md) |
| Inbound | [knowledge_generation](../modules/knowledge_generation.md) |
| Inbound | [module_retirement](../modules/module_retirement.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [knowledge_index](../modules/knowledge_index.md) |
| Outbound | [knowledge_model](../modules/knowledge_model.md) |
| Outbound | [validation](../modules/validation.md) |
| Outbound | [wiki_media](../modules/wiki_media.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [KnowledgeLinkError](../entities/KnowledgeLinkError.md) | Class | 53 | `ValueError` | Field-specific invalid input at the pure link-collection boundary. |
| [LinkSyntax](../entities/LinkSyntax.md) | Enum | 62 | `str`, `Enum` | Source syntax that produced one Markdown-owned observation. |
| [LinkObservation](../entities/LinkObservation.md) | Class | 71 | — | One lossless link occurrence and its deterministic resolution outcome. |
| [_TargetOutcome](../entities/TargetOutcome.md) | Class | 118 | — | — |
| [_PageRegistry](../entities/PageRegistry.md) | Class | 126 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `iter_retained_page_links` | `(pages, documents, *, reference_destinations = None, resolve_local_alias = None)` | — | Resolve links from any retained Markdown file against the canonical registry. |
| `iter_resolved_page_links` | `(pages, documents, *, resolve_local_alias = None)` | — | Resolve supplied Markdown destinations against a single canonical page registry. |
| `collect_link_observations` | `(pages: Sequence[WikiSurfacePage], content_by_page: Mapping[str, str], *, existing_asset_paths: AbstractSet[str] = frozenset()) -> tuple[LinkObservation, ...]` | — | Collect every supported link occurrence without deduplication or limits. |
| `_build_page_registry` | `(pages: Sequence[WikiSurfacePage]) -> tuple[_PageRegistry, tuple[WikiSurfacePage, ...]]` | — | — |
| `_validate_page_content` | `(content_by_page: Mapping[str, str], registry: _PageRegistry) -> dict[str, str]` | — | — |
| `_validate_asset_paths` | `(paths: AbstractSet[str], registry: _PageRegistry) -> frozenset[str]` | — | — |
| `_build_observation` | `(page: WikiSurfacePage, link: MarkdownLinkTarget, syntax: LinkSyntax, registry: _PageRegistry, existing_assets: frozenset[str]) -> LinkObservation \| None` | — | — |
| `_classify_target` | `(*, source_path: str, normalized_target: str, is_image: bool, registry: _PageRegistry, existing_assets: frozenset[str], resolve_local_alias: Callable[[str], str \| None] \| None = None) -> _TargetOutcome` | — | — |
| `_concept_candidates` | `(candidates: Sequence[WikiSurfacePage]) -> _TargetOutcome` | — | — |
| `_malformed` | `() -> _TargetOutcome` | — | — |
| `_expected_page_coordinates` | `(page: WikiSurfacePage, field: str) -> tuple[str, str]` | — | — |
| `_valid_external_uri` | `(value: str, parsed: SplitResult, port: int \| None) -> bool` | — | — |
| `is_valid_external_link_uri` | `(value: str) -> bool` | — | Return whether *value* is a supported absolute external link URI. |
| `_valid_link_locator` | `(value: str, parsed: SplitResult, port: int \| None) -> bool` | — | — |
| `is_valid_link_locator_target` | `(value: str) -> bool` | — | Return whether *value* is a supported ``llm-wiki:`` link target. |
| `_canonical_relative_path` | `(value: str, field: str) -> str` | — | — |
| `_contains_control_character` | `(value: str) -> bool` | — | — |
| `_page_locator` | `(value: str, field: str) -> str` | — | — |

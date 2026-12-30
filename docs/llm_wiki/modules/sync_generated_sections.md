# sync_generated_sections Module

**Path:** `src/llm_wiki_cli/services/sync_generated_sections.py`

## Description

Read-only preflight for source-derived generated sections in retained, uniquely
owned module and entity pages. Expectations come from the active ordinary
renderer and selected live inventory, independently of previously committed wiki
structure. This permits repair even when an older sync committed an altered
member table. Graph-derived relationship and dependency sections remain with
their existing owners.

Repairs replace only the affected generated section extents and restore missing
source-derived sections. Uniquely attributable Description cells are preserved;
Description, Notes, unknown custom sections and unaffected page text retain their
ownership. Duplicate headings or ambiguous orphan/duplicate Description cells
produce an explicit preflight failure instead of guessed attribution.

Verified retained-page plans carry exact originals into the existing guarded
transition executor. Source bytes remain unchanged. Mutation refuses publication;
interrupted publication retains verified recovery data and blocks retry until
that recovery is explicitly resolved. Source selection and page ownership are
checked before a repair can become output work.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `_generate_entity_md`, `_generate_module_md`, `shown_docstring` |
| `.described_pages` | `recorded_rows`, `rows_of_all_sides` |
| `.sync_transitions` | `PageTransitionError`, `PageTransitionPlan`, `RetainedPageRepair` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `dataclasses` | `replace` |
| `llm_wiki_engine.knowledge_evidence` | `semantic_hash_for_file` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.markdown_sections` | `MarkdownSection`, `WrittenRow`, `WrittenTexts`, `close_open_block`, `describe_new_page`, `describe_page`, `description_table_cells`, `format_table_row`, `is_generated_section`, `is_placeholder_description`, `mixed_table_projection`, `normalize_markdown`, `pair_table_rows`, `parse_markdown_document`, `rows_by_name`, `uncover_sections`, `written_rows` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `classify_section_ownership`, `repair_source_page_header` |
| `llm_wiki_engine.source_retirement` | `retired_entity_semantics` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |
| `pathlib` | `Path` |
| `typing` | `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/sync_generated_sections.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/sync_generated_sections.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (1) |
| Outbound | `src` (11) |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_sections` | `(markdown, kind)` | — | Return each generated section with its ownership and all of its copies. |
| `_structural` | `(section, ownership)` | — | — |
| `_rows` | `(text: str) -> dict[str, list]` | — | — |
| `_says_nothing` | `(cells) -> bool` | — | — |
| `_preserve_cells` | `(title, current, generated, path, written: WrittenTexts \| None)` | — | Reject ambiguous attribution instead of using last-duplicate-wins. |
| `_descriptions` | `(text: str) -> list[str]` | — | — |
| `_level_two` | `(markdown: str) -> list[tuple[str, MarkdownSection]]` | — | Return the level-two sections with their titles in lower case. |
| `_divide` | `(existing: str, generated: str, docstring: str \| None) -> tuple[str, str, str]` | — | Return a page up to its generated sections, and the rest of both pages. |
| `repair_source_sections` | `(existing: str, generated: str, kind: PageKind, path: str, docstring: str \| None = None, written: WrittenTexts \| None = None) -> str` | — | Replace only source-derived generated projections, retaining other text. |
| `_source_markdown` | `(owner, inventory, module_pages, entity_pages, module_renderer, entity_renderer)` | — | Return the generated page of one owner and its docstring. |
| `plan_generated_source_repairs` | `(wiki_dir: Path, plan: PageTransitionPlan, manifest: SyncManifest, inventory: Mapping, module_pages: Mapping, entity_pages: Mapping, *, module_renderer = _generate_module_md, entity_renderer = _generate_entity_md) -> tuple[PageTransitionPlan, dict[str, ManifestPageSource]]` | — | Preflight all retained owners and semantic attribution before any write. |

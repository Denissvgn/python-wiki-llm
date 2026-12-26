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
| `.sync_transitions` | `PageTransitionError`, `PageTransitionPlan`, `RetainedPageRepair` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `replace` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.markdown_sections` | `MarkdownSection`, `close_open_block`, `describe_new_page`, `describe_page`, `description_table_cells`, `format_table_row`, `is_generated_section`, `is_placeholder_description`, `mixed_table_projection`, `normalize_markdown`, `parse_markdown_document`, `uncover_sections` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `classify_section_ownership`, `repair_source_page_header` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |
| `pathlib` | `Path` |
| `typing` | `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/bootstrap_runtime.py"]
    n1["src/llm_wiki_cli/services/sync_generated_sections.py"]
    n2["src/llm_wiki_cli/services/sync_runtime.py"]
    n3["src/llm_wiki_cli/services/sync_transitions.py"]
    n4["src/llm_wiki_engine/knowledge_storage.py"]
    n5["src/llm_wiki_engine/knowledge_storage_io.py"]
    n6["src/llm_wiki_engine/markdown_sections.py"]
    n7["src/llm_wiki_engine/section_ownership.py"]
    n8["src/llm_wiki_engine/sync_manifest.py"]
    n9["src/llm_wiki_engine/wiki_surface.py"]
    n0 --> n6
    n0 --> n8
    n0 --> n9
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n3 --> n0
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n8
    n3 --> n9
    n4 --> n7
    n5 --> n4
    n7 --> n6
    n7 --> n9
    n8 --> n4
    n8 --> n5
    click n0 "../modules/bootstrap_runtime.md"
    click n1 "../modules/sync_generated_sections.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_transitions.md"
    click n4 "../modules/knowledge_storage.md"
    click n5 "../modules/knowledge_storage_io.md"
    click n6 "../modules/markdown_sections.md"
    click n7 "../modules/section_ownership.md"
    click n8 "../modules/sync_manifest.md"
    click n9 "../modules/wiki_surface.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Outbound | [bootstrap_runtime](../modules/bootstrap_runtime.md) |
| Outbound | [sync_transitions](../modules/sync_transitions.md) |
| Outbound | [knowledge_storage](../modules/knowledge_storage.md) |
| Outbound | [knowledge_storage_io](../modules/knowledge_storage_io.md) |
| Outbound | [markdown_sections](../modules/markdown_sections.md) |
| Outbound | [section_ownership](../modules/section_ownership.md) |
| Outbound | [sync_manifest](../modules/sync_manifest.md) |
| Outbound | [wiki_surface](../modules/wiki_surface.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_sections` | `(markdown, kind)` | — | Return each generated section with its ownership and all of its copies. |
| `_structural` | `(section, ownership)` | — | — |
| `_preserve_cells` | `(current, generated, path)` | — | Reject ambiguous attribution instead of using last-duplicate-wins. |
| `_level_two` | `(markdown: str) -> list[tuple[str, MarkdownSection]]` | — | Return the level-two sections with their titles in lower case. |
| `_divide` | `(existing: str, generated: str, docstring: str \| None) -> tuple[str, str, str]` | — | Return a page up to its generated sections, and the rest of both pages. |
| `repair_source_sections` | `(existing: str, generated: str, kind: PageKind, path: str, docstring: str \| None = None) -> str` | — | Replace only source-derived generated projections, retaining other text. |
| `_source_markdown` | `(owner, inventory, module_pages, entity_pages, module_renderer, entity_renderer)` | — | Return the generated page of one owner and its docstring. |
| `plan_generated_source_repairs` | `(wiki_dir: Path, plan: PageTransitionPlan, inventory: Mapping, module_pages: Mapping, entity_pages: Mapping, *, module_renderer = _generate_module_md, entity_renderer = _generate_entity_md) -> tuple[PageTransitionPlan, dict[str, ManifestPageSource]]` | — | Preflight all retained owners and semantic attribution before any write. |

# section_ownership Module

**Path:** `src/llm_wiki_engine/section_ownership.py`

## Description

Conservative section ownership, scoped hashes, and semantic merge policy.

Ownership in this module is finer-grained than ``wiki_surface.SurfaceRole``.
The latter remains the compatibility summary for a complete page; this module
describes only the canonical sections that current generation and sync
behavior can identify without guessing.

## Imports

| Source | Symbols |
|--------|---------|
| `.contracts` | `SECTION_OWNERSHIP_EXTENSION_KEY`, `SECTION_OWNERSHIP_SCHEMA_VERSION` |
| `.knowledge_evidence` | `hash_json`, `sha256_bytes` |
| `.markdown_sections` | `GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING`, `GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING`, `GENERATED_OVERLOADS_HEADING`, `SECTION_ORDER_DOMAIN`, `DescribedPage`, `MarkdownSection`, `MarkdownSectionDocument`, `describe_new_page`, `describe_page`, `description_parts`, `is_placeholder_description`, `mixed_table_projection`, `normalize_markdown`, `parse_markdown_document`, `preserve_table_description_cells`, `replace_generated_body`, `section_locator`, `table_description_cells` |
| `.validation` | `require_exact_fields`, `require_int_at_least`, `require_mapping`, `require_nonempty_text`, `require_sequence`, `require_sha256` |
| `.wiki_surface` | `PageKind` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterable`, `Mapping`, `Sequence` |
| `dataclasses` | `dataclass` |
| `enum` | `Enum` |
| `re` | `re` |
| `typing` | `cast` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_engine/section_ownership.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/section_ownership.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (18) |
| Outbound | `src` (5) |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SectionOwnership](../entities/SectionOwnership.md) | Enum | 54 | `str`, `Enum` | The authority boundary of one parsed Markdown section. |
| [SectionOwnershipError](../entities/SectionOwnershipError.md) | Class | 63 | `ValueError` | Field-specific failure for the persisted section ownership contract. |
| [SectionObservation](../entities/SectionObservation.md) | Class | 73 | — | One ordered section plus its exact and ownership-scoped commitments. |
| [PageSectionObservations](../entities/PageSectionObservations.md) | Class | 115 | — | All ordered section observations for one final Markdown page. |
| [SemanticMergeResult](../entities/SemanticMergeResult.md) | Class | 137 | — | Regenerated Markdown and the number of semantic values restored. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_coerce_page_kind` | `(page_kind: PageKind \| str) -> PageKind` | — | — |
| `_top_level_policy` | `(page_kind: PageKind, title: str, canonical_occurrence: int, *, index_preserved: bool) -> SectionOwnership` | — | — |
| `classify_section_ownership` | `(page_kind: PageKind \| str, section: MarkdownSection, *, parent_ownership: SectionOwnership \| None = None, canonical_occurrence: int \| None = None, index_preserved: bool = True) -> SectionOwnership` | — | Classify one section without an optimistic fallback. |
| `_scoped_hashes` | `(section: MarkdownSection, ownership: SectionOwnership) -> tuple[str \| None, str \| None]` | — | — |
| `_preamble_observation` | `(document: MarkdownSectionDocument, page_kind: PageKind, end: int) -> SectionObservation \| None` | — | — |
| `_expected_persisted_ownership` | `(page_kind: PageKind, section: Mapping[str, object], *, parent_ownership: SectionOwnership \| None, canonical_occurrence: int) -> SectionOwnership` | — | — |
| `observe_page_sections` | `(markdown: str, page_locator: str, page_kind: PageKind \| str, *, index_preserved: bool = True) -> PageSectionObservations` | — | Observe ownership and scoped hashes from final post-merge Markdown. |
| `serialize_section_ownership` | `(pages: Iterable[PageSectionObservations]) -> dict[str, object]` | — | Serialize pages deterministically without changing document section order. |
| `validate_section_ownership` | `(payload: object, *, concepts: Mapping[str, tuple[PageKind \| str, str]] \| None = None) -> dict[str, object]` | — | Validate and canonicalize one persisted section ownership extension. |
| `_normalise_section_record` | `(value: object, path: str, *, page_locator: str, seen_sections: set[str]) -> dict[str, object]` | — | — |
| `_section_ordering_hash` | `(page_locator: str, sections: Sequence[Mapping[str, object]]) -> str` | — | — |
| `_section_object` | `(value: object, path: str) -> Mapping[str, object]` | — | — |
| `_section_array` | `(value: object, path: str) -> list[object]` | — | — |
| `_section_fields` | `(value: Mapping[str, object], path: str, allowed: set[str], required: set[str]) -> None` | — | — |
| `_section_string` | `(value: object, path: str) -> str` | — | Preserve raw persisted strings; callers apply their domain constraints. |
| `_section_hash` | `(value: object, path: str) -> str` | — | — |
| `_section_int` | `(value: object, path: str, *, minimum: int) -> int` | — | — |
| `_section_string_array` | `(value: object, path: str) -> list[str]` | — | — |
| `_section_int_array` | `(value: object, path: str, *, minimum: int) -> list[int]` | — | — |
| `section_ownership_extension` | `(pages: Iterable[PageSectionObservations]) -> dict[str, object]` | — | Return the namespaced knowledge-index extension mapping. |
| `_divide_header` | `(text: str) -> tuple[list[str], list[str], list[str]]` | — | Divide the lines above a Description by who has written them. |
| `source_page_header` | `(text: str) -> str` | — | Return what a sync writes above the Description of a module or entity page. |
| `repair_source_page_header` | `(existing: str, generated: str) -> str` | — | Restore changed lines above the Description, and keep those of a person. |
| `_text_lines` | `(text: str) -> list[str]` | — | Return the lines without blank ones and spaces at their end. |
| `_same_text` | `(left: str, right: str) -> bool` | — | — |
| `_merge_description` | `(old: DescribedPage, new: DescribedPage, written: Iterable[str], *, headings: bool) -> str` | — | Return the Description of a regenerated module or entity page. |
| `_texts` | `(value: object) -> tuple[str, ...]` | — | Return the recorded forms of one text. |
| `merge_semantic_markdown` | `(existing: str, generated: str, table_headings: tuple[str, ...], *, old_description: str \| tuple[str, ...] \| None = None, old_table_descriptions: Mapping[str, Mapping[str, str \| tuple[str, ...]]] \| None = None, description: str \| None = None) -> SemanticMergeResult` | — | Preserve what a person has written in regenerated wiki Markdown. |
| `_merge_page` | `(existing: str, generated: str, table_headings: tuple[str, ...], old_description: object, old_tables: Mapping[str, Mapping[str, str \| tuple[str, ...]]], docstring: str \| None, *, overloads: bool = True) -> SemanticMergeResult` | — | Merge the Description first, and the generated sections behind it separately. |
| `_retain_unmarked_overload_guidance` | `(existing: str, result: SemanticMergeResult) -> SemanticMergeResult` | — | The new generated overload section cannot consume authored namesakes. |
| `_tables` | `(semantics: Mapping[str, object], *headings: str) -> dict[str, Mapping]` | — | Return the recorded descriptions by the heading of their table. |
| `merge_entity_semantics` | `(existing: str, generated: str, old_semantics: Mapping[str, object] \| None = None, *, description: str \| None = None) -> SemanticMergeResult` | — | Apply the current entity Description/Attributes/Methods policy. |
| `merge_module_semantics` | `(existing: str, generated: str, old_semantics: Mapping[str, object] \| None = None, *, description: str \| None = None) -> SemanticMergeResult` | — | Apply the current module Description/Classes/Functions policy. |
| `replace_generated_section` | `(existing: str, generated: str, heading: str) -> str` | — | Replace one current generated section without touching other bytes. |

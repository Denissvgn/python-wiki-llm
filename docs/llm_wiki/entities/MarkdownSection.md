# MarkdownSection

**Location:** `src/llm_wiki_engine/markdown_sections.py:154`
**Kind:** Class
**Bases:** —
**Module:** [markdown_sections](../modules/markdown_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One ATX heading and its exact normalized section extent.

``exact_text`` begins at the opening heading and ends immediately before
the next heading of the same or shallower level (or at EOF).  It therefore
includes nested sections and every blank line in that extent.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `page_locator` | `str` | *required* | — |
| `locator` | `str` | *required* | — |
| `ordinal` | `int` | *required* | — |
| `level` | `int` | *required* | — |
| `title` | `str` | *required* | — |
| `heading_path` | `tuple[str, ...]` | *required* | — |
| `occurrence_path` | `tuple[int, ...]` | *required* | — |
| `sibling_occurrence` | `int` | *required* | — |
| `parent_locator` | `str \| None` | *required* | — |
| `child_locators` | `tuple[str, ...]` | *required* | — |
| `start` | `int` | *required* | — |
| `body_start` | `int` | *required* | — |
| `end` | `int` | *required* | — |
| `start_byte` | `int` | *required* | — |
| `body_start_byte` | `int` | *required* | — |
| `end_byte` | `int` | *required* | — |
| `heading_text` | `str` | *required* | — |
| `body` | `str` | *required* | — |
| `exact_text` | `str` | *required* | — |
| `exact_bytes` | `bytes` | *required* | — |
| `exact_hash` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `section_hash` | `() -> str` | `@property` | Compatibility alias for the exact normalized section hash. |
| `occurrence` | `() -> int` | `@property` | Compatibility alias for :attr:`sibling_occurrence`. |
| `path` | `() -> tuple[str, ...]` | `@property` | Compatibility alias for :attr:`heading_path`. |
| `to_payload` | `() -> dict[str, object]` | — | Return a deterministic, JSON-friendly section commitment. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MarkdownSection (src/llm_wiki_engine/markdown_sections.py)"]
    n1["_comparison_header (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_comparison_links (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["_comparison_section (src/llm_wiki_cli/services/drift_comparison.py)"]
    n4["_title_body (src/llm_wiki_cli/services/drift_comparison.py)"]
    n5["_level_two (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n6["parse_markdown_document (src/llm_wiki_engine/markdown_sections.py)"]
    n7["parse_markdown_sections (src/llm_wiki_engine/markdown_sections.py)"]
    n8["_preamble_observation (src/llm_wiki_engine/section_ownership.py)"]
    n9["_scoped_hashes (src/llm_wiki_engine/section_ownership.py)"]
    n10["classify_section_ownership (src/llm_wiki_engine/section_ownership.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/markdown_sections.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
    click n3 "../modules/drift_comparison.md"
    click n4 "../modules/drift_comparison.md"
    click n5 "../modules/sync_generated_sections.md"
    click n6 "../modules/markdown_sections.md"
    click n7 "../modules/markdown_sections.md"
    click n8 "../modules/section_ownership.md"
    click n9 "../modules/section_ownership.md"
    click n10 "../modules/section_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [markdown_sections](../modules/markdown_sections.md) | 4 | `body`, `body_start`, `body_start_byte`, `child_locators`, `end`, `end_byte`, `exact_bytes`, `exact_hash`, `exact_text`, `heading_path`, `heading_text`, `level` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_header` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_links` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_section` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_title_body` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_level_two` | type_reference | [sync_generated_sections](../modules/sync_generated_sections.md) | — |
| `parse_markdown_document` | call | [markdown_sections](../modules/markdown_sections.md) | 1 |
| `parse_markdown_document` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `parse_markdown_sections` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `_preamble_observation` | type_reference | [section_ownership](../modules/section_ownership.md) | — |
| `_scoped_hashes` | type_reference | [section_ownership](../modules/section_ownership.md) | — |
| `classify_section_ownership` | type_reference | [section_ownership](../modules/section_ownership.md) | — |

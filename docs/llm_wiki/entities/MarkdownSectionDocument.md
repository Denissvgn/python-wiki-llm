# MarkdownSectionDocument

**Location:** `src/llm_wiki_engine/markdown_sections.py:157`
**Kind:** Class
**Bases:** —
**Module:** [markdown_sections](../modules/markdown_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Normalized Markdown plus its ordered hierarchy commitment.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `page_locator` | `str` | *required* | — |
| `normalized_markdown` | `str` | *required* | — |
| `normalized_bytes` | `bytes` | *required* | — |
| `exact_hash` | `str` | *required* | — |
| `sections` | `tuple[MarkdownSection, ...]` | *required* | — |
| `ordering_hash` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__iter__` | `()` | — | — |
| `__len__` | `() -> int` | — | — |
| `__getitem__` | `(index)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MarkdownSectionDocument (src/llm_wiki_engine/markdown_sections.py)"]
    n1["_comparison_header (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_comparison_links (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["_title_body (src/llm_wiki_cli/services/drift_comparison.py)"]
    n4["parse_markdown_document (src/llm_wiki_engine/markdown_sections.py)"]
    n5["_preamble_observation (src/llm_wiki_engine/section_ownership.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/markdown_sections.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
    click n3 "../modules/drift_comparison.md"
    click n4 "../modules/markdown_sections.md"
    click n5 "../modules/section_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [markdown_sections](../modules/markdown_sections.md) | 3 | `exact_hash`, `normalized_bytes`, `normalized_markdown`, `ordering_hash`, `page_locator`, `sections` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_header` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_links` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_title_body` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `parse_markdown_document` | call | [markdown_sections](../modules/markdown_sections.md) | 1 |
| `parse_markdown_document` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `_preamble_observation` | type_reference | [section_ownership](../modules/section_ownership.md) | — |

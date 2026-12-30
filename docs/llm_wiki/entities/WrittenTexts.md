# WrittenTexts

**Location:** `src/llm_wiki_engine/markdown_sections.py:682`
**Kind:** Type alias
**Bases:** —
**Module:** [markdown_sections](../modules/markdown_sections.md)
**Target:** `Callable[[str, str, int], Sequence[tuple[str, ...]]]`

## Description

_Auto-generated from `WrittenTexts` in `src/llm_wiki_engine/markdown_sections.py`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WrittenTexts (src/llm_wiki_engine/markdown_sections.py)"]
    n1["recorded_rows (src/llm_wiki_cli/services/described_pages.py)"]
    n2["rows_of_all_sides (src/llm_wiki_cli/services/described_pages.py)"]
    n3["_rows_that_go (src/llm_wiki_cli/services/drift_comparison.py)"]
    n4["_written_texts (src/llm_wiki_cli/services/drift_content.py)"]
    n5["src/llm_wiki_cli/services/page_custody.py"]
    n6["_preserve_cells (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n7["repair_source_sections (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n8["_rows_of_returned_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_Search.other_texts (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/markdown_sections.md"
    click n1 "../modules/described_pages.md"
    click n2 "../modules/described_pages.md"
    click n3 "../modules/drift_comparison.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/page_custody.md"
    click n6 "../modules/sync_generated_sections.md"
    click n7 "../modules/sync_generated_sections.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [markdown_sections](../modules/markdown_sections.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `recorded_rows` | type_reference | [described_pages](../modules/described_pages.md) | — |
| `rows_of_all_sides` | type_reference | [described_pages](../modules/described_pages.md) | — |
| `_rows_that_go` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_written_texts` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `page_custody` | import | [page_custody](../modules/page_custody.md) | — |
| `_preserve_cells` | type_reference | [sync_generated_sections](../modules/sync_generated_sections.md) | — |
| `repair_source_sections` | type_reference | [sync_generated_sections](../modules/sync_generated_sections.md) | — |
| `_rows_of_returned_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_Search.other_texts` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |

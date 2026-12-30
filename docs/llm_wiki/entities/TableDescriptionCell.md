# TableDescriptionCell

**Location:** `src/llm_wiki_engine/markdown_sections.py:245`
**Kind:** Class
**Bases:** —
**Module:** [markdown_sections](../modules/markdown_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One table Description cell without lossy duplicate-key collapse.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `key` | `str` | *required* | — |
| `occurrence` | `int` | *required* | — |
| `description` | `str` | *required* | — |
| `row_index` | `int` | *required* | — |
| `cells` | `tuple[str, ...]` | *required* | — |
| `description_index` | `int` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TableDescriptionCell (src/llm_wiki_engine/markdown_sections.py)"]
    n1["_rows_that_go (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["description_table_cells (src/llm_wiki_engine/markdown_sections.py)"]
    n3["pair_table_rows (src/llm_wiki_engine/markdown_sections.py)"]
    n4["rows_by_name (src/llm_wiki_engine/markdown_sections.py)"]
    n5["written_rows (src/llm_wiki_engine/markdown_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/markdown_sections.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/markdown_sections.md"
    click n3 "../modules/markdown_sections.md"
    click n4 "../modules/markdown_sections.md"
    click n5 "../modules/markdown_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [markdown_sections](../modules/markdown_sections.md) | 0 | `cells`, `description`, `description_index`, `key`, `occurrence`, `row_index` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_rows_that_go` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `description_table_cells` | call | [markdown_sections](../modules/markdown_sections.md) | 1 |
| `description_table_cells` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `pair_table_rows` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `rows_by_name` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `written_rows` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |

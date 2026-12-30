# WrittenRow

**Location:** `src/llm_wiki_engine/markdown_sections.py:686`
**Kind:** Class
**Bases:** —
**Module:** [markdown_sections](../modules/markdown_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A table row together with the forms of the text that a sync has written into it.

Without any form, nobody knows the text. Then the row can show an edited one.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `cell` | `TableDescriptionCell` | *required* | — |
| `forms` | `tuple[str, ...]` | `()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `is_edited` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WrittenRow (src/llm_wiki_engine/markdown_sections.py)"]
    n1["_preserve_cells (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n2["pair_table_rows (src/llm_wiki_engine/markdown_sections.py)"]
    n3["written_rows (src/llm_wiki_engine/markdown_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/markdown_sections.md"
    click n1 "../modules/sync_generated_sections.md"
    click n2 "../modules/markdown_sections.md"
    click n3 "../modules/markdown_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [markdown_sections](../modules/markdown_sections.md) | 1 | `cell`, `forms` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_preserve_cells` | call | [sync_generated_sections](../modules/sync_generated_sections.md) | 1 |
| `pair_table_rows` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `written_rows` | call | [markdown_sections](../modules/markdown_sections.md) | 1 |
| `written_rows` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |

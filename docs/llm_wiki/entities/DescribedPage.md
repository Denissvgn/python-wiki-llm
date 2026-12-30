# DescribedPage

**Location:** `src/llm_wiki_engine/markdown_sections.py:1058`
**Kind:** Class
**Bases:** —
**Module:** [markdown_sections](../modules/markdown_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A module or entity page, divided at its Description.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `text` | `str` | *required* | — |
| `start` | `int` | *required* | — |
| `end` | `int` | *required* | — |
| `description` | `str` | *required* | — |
| `parts` | `Mapping[tuple[int, str, int], str]` | *required* | — |
| `headings` | `Mapping[int, tuple[int, str, int]]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `after` | `() -> str` | `@property` | The page from the first generated section on. |
| `front` | `(description: str) -> str` | — | Return the page up to that section with another description. |
| `following_sections` | `() -> dict[str, str]` | — | Return the first line of each section after it by its title in lower case. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DescribedPage (src/llm_wiki_engine/markdown_sections.py)"]
    n1["_Description.of (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["src/llm_wiki_cli/services/merge_conflicts.py"]
    n3["_describe (src/llm_wiki_engine/markdown_sections.py)"]
    n4["describe_new_page (src/llm_wiki_engine/markdown_sections.py)"]
    n5["describe_page (src/llm_wiki_engine/markdown_sections.py)"]
    n6["_merge_description (src/llm_wiki_engine/section_ownership.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/markdown_sections.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/merge_conflicts.md"
    click n3 "../modules/markdown_sections.md"
    click n4 "../modules/markdown_sections.md"
    click n5 "../modules/markdown_sections.md"
    click n6 "../modules/section_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [markdown_sections](../modules/markdown_sections.md) | 3 | `description`, `end`, `headings`, `parts`, `start`, `text` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Description.of` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `merge_conflicts` | import | [merge_conflicts](../modules/merge_conflicts.md) | — |
| `_describe` | call | [markdown_sections](../modules/markdown_sections.md) | 1 |
| `_describe` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `describe_new_page` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `describe_page` | type_reference | [markdown_sections](../modules/markdown_sections.md) | — |
| `_merge_description` | type_reference | [section_ownership](../modules/section_ownership.md) | — |

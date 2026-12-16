# SectionDifference

**Location:** `src/llm_wiki_cli/services/drift_comparison.py:51`
**Kind:** Class
**Bases:** —
**Module:** [drift_comparison](../modules/drift_comparison.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `SectionDifference` in `src/llm_wiki_cli/services/drift_comparison.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `locator` | `str` | *required* | — |
| `heading_path` | `tuple[str, ...]` | *required* | — |
| `reason` | `str` | *required* | — |
| `expected_hash` | `str \| None` | *required* | — |
| `actual_hash` | `str \| None` | *required* | — |
| `obsolete_rows` | `tuple[str, ...]` | `()` | — |
| `row_delta` | `_RowDelta \| None` | `None` | — |
| `row_key` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionDifference (src/llm_wiki_cli/services/drift_comparison.py)"]
    n1["_comparison_retired (src/llm_wiki_cli/services/drift_comparison.py)"]
    n2["_index_row_differences (src/llm_wiki_cli/services/drift_comparison.py)"]
    n3["compare_page (src/llm_wiki_cli/services/drift_comparison.py)"]
    n4["_difference (src/llm_wiki_cli/services/drift_content.py)"]
    n5["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n6["_row_mismatches (src/llm_wiki_cli/services/drift_content.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/drift_comparison.md"
    click n1 "../modules/drift_comparison.md"
    click n2 "../modules/drift_comparison.md"
    click n3 "../modules/drift_comparison.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_content.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_comparison](../modules/drift_comparison.md) | 0 | `actual_hash`, `expected_hash`, `heading_path`, `locator`, `obsolete_rows`, `reason`, `row_delta`, `row_key` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_comparison_retired` | call | [drift_comparison](../modules/drift_comparison.md) | 1 |
| `_comparison_retired` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_index_row_differences` | call | [drift_comparison](../modules/drift_comparison.md) | 2 |
| `_index_row_differences` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `compare_page` | call | [drift_comparison](../modules/drift_comparison.md) | 4 |
| `_difference` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_row_mismatches` | call | [drift_content](../modules/drift_content.md) | 1 |

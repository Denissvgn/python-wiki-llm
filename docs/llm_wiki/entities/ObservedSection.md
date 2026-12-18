# ObservedSection

**Location:** `src/llm_wiki_cli/services/drift_sections.py:59`
**Kind:** Class
**Bases:** —
**Module:** [drift_sections](../modules/drift_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One exact page/section coordinate. A governance UID belongs to the page.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `str` | *required* | — |
| `path` | `str` | *required* | — |
| `locator` | `str` | *required* | — |
| `uid` | `str \| None` | *required* | — |
| `heading_path` | `tuple[str, ...]` | *required* | — |
| `page_locator` | `str` | *required* | — |
| `page_kind` | `str` | *required* | — |
| `retained` | `bool` | *required* | — |
| `entity_name` | `str \| None` | *required* | — |
| `occurrence` | `int \| None` | *required* | — |
| `ownership` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ObservedSection (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["PageTarget.matches (src/llm_wiki_cli/services/drift_mapping.py)"]
    n2["_join (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 0 | `entity_name`, `heading_path`, `locator`, `occurrence`, `ownership`, `page_kind`, `page_locator`, `path`, `retained`, `source`, `uid` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PageTarget.matches` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_join` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `_join` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

# OwnerFailure

**Location:** `src/llm_wiki_cli/services/drift_sections.py:345`
**Kind:** Class
**Bases:** —
**Module:** [drift_sections](../modules/drift_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Keep the original failed charge instead of retrying an unavailable basis.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `field` | `str` | *required* | — |
| `code` | `str` | *required* | — |
| `fallback` | `str \| None` | *required* | — |
| `work` | `Mapping[str, int]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnerFailure (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["src/llm_wiki_cli/services/drift_mapping.py"]
    n2["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n3["read_recorded_ownership (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_mapping.md"
    click n2 "../modules/drift_sections.md"
    click n3 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 0 | `code`, `fallback`, `field`, `work` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `read_recorded_ownership` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `read_recorded_ownership` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

# FactImpact

**Location:** `src/llm_wiki_cli/services/drift_mapping.py:88`
**Kind:** Class
**Bases:** —
**Module:** [drift_mapping](../modules/drift_mapping.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Direct destinations. The endpoint also carries the shared indirect work.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `rule` | `str` | *required* | — |
| `change` | `FactChange` | *required* | — |
| `before` | `tuple[PageTarget \| ViewPage, ...]` | *required* | — |
| `after` | `tuple[PageTarget \| ViewPage, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FactImpact (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1 --> n0
    click n0 "../modules/drift_mapping.md"
    click n1 "../modules/drift_mapping.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_mapping](../modules/drift_mapping.md) | 0 | `after`, `before`, `change`, `rule` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `map_affected_sections` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |

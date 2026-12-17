# SectionImpact

**Location:** `src/llm_wiki_cli/services/drift_mapping.py:89`
**Kind:** Class
**Bases:** —
**Module:** [drift_mapping](../modules/drift_mapping.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `SectionImpact` in `src/llm_wiki_cli/services/drift_mapping.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base` | `EndpointMapping` | *required* | — |
| `head` | `EndpointMapping` | *required* | — |
| `changes` | `tuple[FactImpact, ...]` | *required* | — |
| `identities` | `tuple[tuple[PageTarget, PageTarget], ...]` | *required* | — |
| `rules` | `tuple[RuleFacts, ...]` | *required* | — |
| `history` | `HistoricalProof` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `complete` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionImpact (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1["src/llm_wiki_cli/services/drift_content.py"]
    n2["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_mapping.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_mapping.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_mapping](../modules/drift_mapping.md) | 1 | `base`, `changes`, `head`, `history`, `identities`, `rules` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_content` | import | [drift_content](../modules/drift_content.md) | — |
| `map_affected_sections` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |

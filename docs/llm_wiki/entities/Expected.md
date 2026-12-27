# _Expected

**Location:** `src/llm_wiki_cli/services/drift_content.py:200`
**Kind:** Class
**Bases:** —
**Module:** [drift_content](../modules/drift_content.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Expected` in `src/llm_wiki_cli/services/drift_content.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `pages` | `Mapping[str, str]` | *required* | — |
| `owners` | `Mapping[str, OwnedPage \| ViewPage]` | *required* | — |
| `views` | `ViewProjection` | *required* | — |
| `rules` | `tuple[RuleFacts, ...]` | *required* | — |
| `docstrings` | `Mapping[str, str]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Expected (src/llm_wiki_cli/services/drift_content.py)"]
    n1["_attribute_gaps (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_content.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_content](../modules/drift_content.md) | 0 | `docstrings`, `owners`, `pages`, `rules`, `views` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_attribute_gaps` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_expected_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |

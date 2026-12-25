# _Inspection

**Location:** `src/llm_wiki_cli/services/drift_content.py:332`
**Kind:** Class
**Bases:** —
**Module:** [drift_content](../modules/drift_content.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Inspection` in `src/llm_wiki_cli/services/drift_content.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `excluded` | `Mapping[str, frozenset[str]]` | *required* | — |
| `mismatches` | `tuple[ContentMismatch, ...]` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |
| `observed` | `Mapping[str, str]` | *required* | — |
| `index_omissions` | `Mapping[str, frozenset[str]]` | *required* | — |
| `limited` | `Mapping[str, frozenset[str]]` | *required* | — |
| `texts` | `Mapping[str, str \| None]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `without` | `(pages: Set[str]) -> RuleFacts` | — | Restate the evidence for all pages except these. |
| `covers` | `(item: ContentMismatch) -> bool` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Inspection (src/llm_wiki_cli/services/drift_content.py)"]
    n1["_attribute_gaps (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_content.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_content](../modules/drift_content.md) | 2 | `evidence`, `excluded`, `index_omissions`, `limited`, `mismatches`, `observed`, `texts` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_attribute_gaps` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |

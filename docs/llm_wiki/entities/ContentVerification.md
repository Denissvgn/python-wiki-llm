# ContentVerification

**Location:** `src/llm_wiki_cli/services/drift_content.py:59`
**Kind:** Class
**Bases:** —
**Module:** [drift_content](../modules/drift_content.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Carry identical mismatches or proven subsets for the same owner.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `mapping` | `SectionImpact` | *required* | — |
| `introduced` | `tuple[ContentMismatch, ...]` | *required* | — |
| `base_debt` | `tuple[ContentMismatch, ...]` | *required* | — |
| `unclassified` | `tuple[ContentMismatch, ...]` | *required* | — |
| `resolved` | `tuple[ContentMismatch, ...]` | *required* | — |
| `rules` | `tuple[RuleFacts, ...]` | *required* | — |
| `base_flows` | `Mapping[str, FlowVerification]` | *required* | — |
| `head_flows` | `Mapping[str, FlowVerification]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `complete` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContentVerification (src/llm_wiki_cli/services/drift_content.py)"]
    n1["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n1 --> n0
    click n0 "../modules/drift_content.md"
    click n1 "../modules/drift_content.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_content](../modules/drift_content.md) | 1 | `base_debt`, `base_flows`, `head_flows`, `introduced`, `mapping`, `resolved`, `rules`, `unclassified` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `verify_generated_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `verify_generated_content` | type_reference | [drift_content](../modules/drift_content.md) | — |

# ContentVerification

**Location:** `src/llm_wiki_cli/services/drift_content.py:70`
**Kind:** Class
**Bases:** —
**Module:** [drift_content](../modules/drift_content.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Carry identical mismatches or proven subsets for the same owner.

The verdict rests on `rules`: every page in scope was rendered from
committed source and compared. `analysis` holds what committed ownership
metadata and static analysis could not establish about that source. No
generated page claims it, so a gap there cannot hide a mismatch or make
the comparison incomplete.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `mapping` | `SectionImpact` | *required* | — |
| `introduced` | `tuple[ContentMismatch, ...]` | *required* | — |
| `base_debt` | `tuple[ContentMismatch, ...]` | *required* | — |
| `unclassified` | `tuple[ContentMismatch, ...]` | *required* | — |
| `resolved` | `tuple[ContentMismatch, ...]` | *required* | — |
| `rules` | `tuple[RuleFacts, ...]` | *required* | — |
| `analysis` | `tuple[RuleFacts, ...]` | *required* | — |
| `base_flows` | `Mapping[str, FlowVerification]` | *required* | — |
| `head_flows` | `Mapping[str, FlowVerification]` | *required* | — |
| `caused` | `tuple[RuleFacts, ...]` | `()` | — |
| `older` | `RuleFacts \| None` | `None` | — |
| `reaches_wiki` | `bool` | `True` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `complete` | `() -> bool` | `@property` | — |
| `attributed` | `() -> ContentVerification` | — | Let the verdict on a proposed change rest on the gaps that it causes. |
| `definitions` | `() -> dict[str, dict]` | — | Plan a report. Accepted policy may also require analysis, never waive a rule. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContentVerification (src/llm_wiki_cli/services/drift_content.py)"]
    n1["ContentVerification.attributed (src/llm_wiki_cli/services/drift_content.py)"]
    n2["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_manifest_changed (src/llm_wiki_cli/services/drift_ownership.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_content.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_content](../modules/drift_content.md) | 3 | `analysis`, `base_debt`, `base_flows`, `caused`, `head_flows`, `introduced`, `mapping`, `older`, `reaches_wiki`, `resolved`, `rules`, `unclassified` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ContentVerification.attributed` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `verify_generated_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `verify_generated_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_manifest_changed` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |

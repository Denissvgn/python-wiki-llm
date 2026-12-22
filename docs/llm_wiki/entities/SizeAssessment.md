# SizeAssessment

**Location:** `src/llm_wiki_cli/services/large_draft_policy.py:69`
**Kind:** Class
**Bases:** —
**Module:** [large_draft_policy](../modules/large_draft_policy.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A draft-review outcome still needs independent validation and merge review.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `disposition` | `Literal['ordinary', 'draft-review', 'hold', 'blocked', 'skip']` | *required* | — |
| `plan` | `SyncGuardPlan` | *required* | — |
| `effective_limits` | `tuple[tuple[str, int], ...]` | `()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SizeAssessment (src/llm_wiki_cli/services/large_draft_policy.py)"]
    n1["DraftPreview (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n2["_assess (src/llm_wiki_cli/services/large_draft_policy.py)"]
    n3["src/llm_wiki_cli/services/large_draft_preview.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/large_draft_policy.md"
    click n1 "../modules/large_draft_preview.md"
    click n2 "../modules/large_draft_policy.md"
    click n3 "../modules/large_draft_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [large_draft_policy](../modules/large_draft_policy.md) | 0 | `disposition`, `effective_limits`, `plan` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `DraftPreview` | [large_draft_preview](../modules/large_draft_preview.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_assess` | call | [large_draft_policy](../modules/large_draft_policy.md) | 7 |
| `_assess` | type_reference | [large_draft_policy](../modules/large_draft_policy.md) | — |
| `large_draft_preview` | import | [large_draft_preview](../modules/large_draft_preview.md) | — |

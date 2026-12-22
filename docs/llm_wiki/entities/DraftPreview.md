# DraftPreview

**Location:** `src/llm_wiki_cli/services/large_draft_preview.py:60`
**Kind:** Class
**Bases:** `SizeAssessment`
**Module:** [large_draft_preview](../modules/large_draft_preview.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `DraftPreview` in `src/llm_wiki_cli/services/large_draft_preview.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `binding_digest` | `str` | `''` | — |
| `output_digest` | `str` | `''` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DraftPreview (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n1["SizeAssessment (src/llm_wiki_cli/services/large_draft_policy.py)"]
    n2["_preview (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n3["preview_large_draft (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n4["revalidate_large_draft (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/large_draft_preview.md"
    click n1 "../modules/large_draft_policy.md"
    click n2 "../modules/large_draft_preview.md"
    click n3 "../modules/large_draft_preview.md"
    click n4 "../modules/large_draft_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [large_draft_preview](../modules/large_draft_preview.md) | 0 | `binding_digest`, `output_digest` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `SizeAssessment` | [large_draft_policy](../modules/large_draft_policy.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_preview` | call | [large_draft_preview](../modules/large_draft_preview.md) | 1 |
| `_preview` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `preview_large_draft` | call | [large_draft_preview](../modules/large_draft_preview.md) | 1 |
| `preview_large_draft` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `revalidate_large_draft` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |

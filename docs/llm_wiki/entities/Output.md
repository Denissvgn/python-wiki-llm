# _Output

**Location:** `src/llm_wiki_cli/services/large_draft_preview.py:140`
**Kind:** Class
**Bases:** —
**Module:** [large_draft_preview](../modules/large_draft_preview.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Output` in `src/llm_wiki_cli/services/large_draft_preview.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `markdown` | `int` | *required* | — |
| `blob_bytes` | `int` | *required* | — |
| `removed` | `int` | *required* | — |
| `bookkeeping_only` | `bool` | *required* | — |
| `output_digest` | `str` | *required* | — |
| `oversized` | `int` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Output (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n1["_measure (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n1 --> n0
    click n0 "../modules/large_draft_preview.md"
    click n1 "../modules/large_draft_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [large_draft_preview](../modules/large_draft_preview.md) | 0 | `blob_bytes`, `bookkeeping_only`, `markdown`, `output_digest`, `oversized`, `removed` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_measure` | call | [large_draft_preview](../modules/large_draft_preview.md) | 1 |
| `_measure` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |

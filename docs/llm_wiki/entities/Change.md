# Change

**Location:** `src/llm_wiki_cli/services/drift_ownership.py:54`
**Kind:** Class
**Bases:** —
**Module:** [drift_ownership](../modules/drift_ownership.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Change` in `src/llm_wiki_cli/services/drift_ownership.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `target_repository_id` | `str` | *required* | — |
| `target_branch` | `str` | *required* | — |
| `head_repository_id` | `str` | *required* | — |
| `branch` | `str` | *required* | — |
| `head_sha` | `str` | *required* | — |
| `writer` | `AuthenticatedWriter \| None` | `None` | — |
| `queued` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Change (src/llm_wiki_cli/services/drift_ownership.py)"]
    n1["_compare (src/llm_wiki_cli/services/drift_action.py)"]
    n2["_authority (src/llm_wiki_cli/services/drift_ownership.py)"]
    n3["evaluate_ownership (src/llm_wiki_cli/services/drift_ownership.py)"]
    n4["src/llm_wiki_cli/services/large_draft_preview.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_ownership.md"
    click n1 "../modules/drift_action.md"
    click n2 "../modules/drift_ownership.md"
    click n3 "../modules/drift_ownership.md"
    click n4 "../modules/large_draft_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_ownership](../modules/drift_ownership.md) | 0 | `branch`, `head_repository_id`, `head_sha`, `queued`, `target_branch`, `target_repository_id`, `writer` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_compare` | call | [drift_action](../modules/drift_action.md) | 1 |
| `_authority` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `evaluate_ownership` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `large_draft_preview` | import | [large_draft_preview](../modules/large_draft_preview.md) | — |

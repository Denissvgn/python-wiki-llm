# _Event

**Location:** `src/llm_wiki_cli/services/drift_action.py:22`
**Kind:** Class
**Bases:** —
**Module:** [drift_action](../modules/drift_action.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Event` in `src/llm_wiki_cli/services/drift_action.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `base_sha` | `str` | *required* | — |
| `head_sha` | `str` | *required* | — |
| `policy_sha` | `str` | *required* | — |
| `src_dir` | `str` | *required* | — |
| `wiki_dir` | `str` | *required* | — |
| `repository` | `str` | *required* | — |
| `base_ref` | `str` | *required* | — |
| `head_repository` | `str` | *required* | — |
| `head_ref` | `str` | *required* | — |
| `event_kind` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Event (src/llm_wiki_cli/services/drift_action.py)"]
    n1["_compare (src/llm_wiki_cli/services/drift_action.py)"]
    n2["_unavailable (src/llm_wiki_cli/services/drift_action.py)"]
    n3["delivery_id (src/llm_wiki_cli/services/drift_action.py)"]
    n4["main (src/llm_wiki_cli/services/drift_action.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_action.md"
    click n1 "../modules/drift_action.md"
    click n2 "../modules/drift_action.md"
    click n3 "../modules/drift_action.md"
    click n4 "../modules/drift_action.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_action](../modules/drift_action.md) | 0 | `base_ref`, `base_sha`, `event_kind`, `head_ref`, `head_repository`, `head_sha`, `policy_sha`, `repository`, `src_dir`, `wiki_dir` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_compare` | type_reference | [drift_action](../modules/drift_action.md) | — |
| `_unavailable` | type_reference | [drift_action](../modules/drift_action.md) | — |
| `delivery_id` | call | [drift_action](../modules/drift_action.md) | 1 |
| `main` | call | [drift_action](../modules/drift_action.md) | 1 |

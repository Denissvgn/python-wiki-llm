# DraftLease

**Location:** `src/llm_wiki_cli/services/large_draft_preview.py:42`
**Kind:** Class
**Bases:** —
**Module:** [large_draft_preview](../modules/large_draft_preview.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Current trusted host state. Expiry is an integer UTC Unix timestamp.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `lease_id` | `str` | *required* | — |
| `installation_id` | `str` | *required* | — |
| `expires_at` | `int` | *required* | — |
| `accepted` | `AcceptedPolicy` | *required* | — |
| `change` | `Change` | *required* | — |
| `accepted_wiki_digest` | `str` | *required* | — |
| `host_limits` | `dict[str, int]` | *required* | — |
| `log_date` | `str` | `field(default_factory=lambda: current_host().today().isoformat())` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DraftLease (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n1["_active (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n2["_dry_run (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n3["_preview (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n4["_validate_wiki (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n5["preview_large_draft (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n6["revalidate_large_draft (src/llm_wiki_cli/services/large_draft_preview.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/large_draft_preview.md"
    click n1 "../modules/large_draft_preview.md"
    click n2 "../modules/large_draft_preview.md"
    click n3 "../modules/large_draft_preview.md"
    click n4 "../modules/large_draft_preview.md"
    click n5 "../modules/large_draft_preview.md"
    click n6 "../modules/large_draft_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [large_draft_preview](../modules/large_draft_preview.md) | 0 | `accepted`, `accepted_wiki_digest`, `change`, `expires_at`, `host_limits`, `installation_id`, `lease_id`, `log_date` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_active` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `_dry_run` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `_preview` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `_validate_wiki` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `preview_large_draft` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |
| `revalidate_large_draft` | type_reference | [large_draft_preview](../modules/large_draft_preview.md) | — |

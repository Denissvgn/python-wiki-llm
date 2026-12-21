# AuthenticatedWriter

**Location:** `src/llm_wiki_cli/services/drift_ownership.py:43`
**Kind:** Class
**Bases:** —
**Module:** [drift_ownership](../modules/drift_ownership.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Verified principal for this exact ref, commit and integration basis.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `repository_id` | `str` | *required* | — |
| `branch` | `str` | *required* | — |
| `identity` | `str` | *required* | — |
| `head_sha` | `str` | *required* | — |
| `target_sha` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_ownership](../modules/drift_ownership.md) | 0 | `branch`, `head_sha`, `identity`, `repository_id`, `target_sha` |

# NarrativeTopic

**Location:** `src/llm_wiki_cli/services/drift_ownership.py:64`
**Kind:** Class
**Bases:** —
**Module:** [drift_ownership](../modules/drift_ownership.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Accepted source-relative inputs for a wiki-relative page or ATX section.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `topic` | `str` | *required* | — |
| `owner` | `str` | *required* | — |
| `sources` | `tuple[str, ...]` | *required* | — |
| `path` | `str` | *required* | — |
| `anchor` | `str \| None` | *required* | — |
| `reviewers` | `tuple[str, ...]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_ownership](../modules/drift_ownership.md) | 1 | `anchor`, `owner`, `path`, `reviewers`, `sources`, `topic` |

# _RequiredSnapshot

**Location:** `src/llm_wiki_cli/services/wiki_git_delivery.py:41`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [wiki_git_delivery](../modules/wiki_git_delivery.md)

## Description

_Auto-generated from `_RequiredSnapshot` in `src/llm_wiki_cli/services/wiki_git_delivery.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `expected` | `dict[str, bytes]` | *required* | — |
| `markdown` | `set[str]` | *required* | — |
| `absent` | `set[str]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_RequiredSnapshot (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n1["NamedTuple"]
    n2["_check_handoff (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n3["_required_snapshot (src/llm_wiki_cli/services/wiki_git_delivery.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/wiki_git_delivery.md"
    click n2 "../modules/wiki_git_delivery.md"
    click n3 "../modules/wiki_git_delivery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_git_delivery](../modules/wiki_git_delivery.md) | 0 | `absent`, `expected`, `markdown` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NamedTuple` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_handoff` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |
| `_required_snapshot` | call | [wiki_git_delivery](../modules/wiki_git_delivery.md) | 1 |
| `_required_snapshot` | type_reference | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |

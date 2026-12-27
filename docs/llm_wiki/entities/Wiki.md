# _Wiki

**Location:** `src/llm_wiki_cli/services/drift_content.py:119`
**Kind:** Class
**Bases:** —
**Module:** [drift_content](../modules/drift_content.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Wiki` in `src/llm_wiki_cli/services/drift_content.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `root` | `Path \| None` | *required* | — |
| `pages` | `Mapping[str, PageKind]` | *required* | — |
| `manifest` | `SyncManifest \| None` | *required* | — |
| `gaps` | `tuple[str, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Wiki (src/llm_wiki_cli/services/drift_content.py)"]
    n1["_committed_wiki (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_enabled_views (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n4["_former_owner (src/llm_wiki_cli/services/drift_content.py)"]
    n5["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n6["_retired_content (src/llm_wiki_cli/services/drift_content.py)"]
    n7["_with_ownership (src/llm_wiki_cli/services/drift_content.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/drift_content.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_content.md"
    click n7 "../modules/drift_content.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_content](../modules/drift_content.md) | 0 | `gaps`, `manifest`, `pages`, `root` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_committed_wiki` | call | [drift_content](../modules/drift_content.md) | 3 |
| `_committed_wiki` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_enabled_views` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_former_owner` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_retired_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_with_ownership` | type_reference | [drift_content](../modules/drift_content.md) | — |

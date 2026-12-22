# SyncCheckRequest

**Location:** `src/llm_wiki_cli/services/sync_service.py:103`
**Kind:** Class
**Bases:** —
**Module:** [sync_service](../modules/sync_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A check or source-only preview of local committed Git input.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source_root` | `str \| Path` | `'.'` | — |
| `wiki_root` | `str \| Path` | `DEFAULT_WIKI_DIR` | — |
| `diff` | `str \| None` | `None` | — |
| `source_only` | `bool` | `False` | — |
| `output_format` | `Literal['json', 'markdown']` | `'markdown'` | — |
| `source_selection` | `str \| None` | `None` | — |
| `include_tests` | `tuple[str, ...]` | `()` | — |
| `helper_cache_dir` | `str \| Path \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncCheckRequest (src/llm_wiki_cli/services/sync_service.py)"]
    n1["check_sync (src/llm_wiki_cli/services/drift_check.py)"]
    n2["sync_check_request_from_args (src/llm_wiki_cli/services/sync_service.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/sync_service.md"
    click n1 "../modules/drift_check.md"
    click n2 "../modules/sync_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_service](../modules/sync_service.md) | 0 | `diff`, `helper_cache_dir`, `include_tests`, `output_format`, `source_only`, `source_root`, `source_selection`, `wiki_root` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `check_sync` | type_reference | [drift_check](../modules/drift_check.md) | — |
| `sync_check_request_from_args` | call | [sync_service](../modules/sync_service.md) | 1 |
| `sync_check_request_from_args` | type_reference | [sync_service](../modules/sync_service.md) | — |

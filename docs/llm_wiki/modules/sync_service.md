# sync_service Module

**Path:** `src/llm_wiki_cli/services/sync_service.py`

## Description

Typed sync inputs and results shared by the CLI, the Python API and engines.

Importing this module is cheap; the sync implementation lives in
:mod:`llm_wiki_cli.services.sync_runtime` and is loaded on first use.

## Imports

| Source | Symbols |
|--------|---------|
| `.sync_guards` | `SyncGuardPlan` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.path_policy` | `DEFAULT_WIKI_DIR` |
| `pathlib` | `Path` |
| `typing` | `Any`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/api.py"]
    n1["src/llm_wiki_cli/cli.py"]
    n2["src/llm_wiki_cli/engine/__init__.py"]
    n3["src/llm_wiki_cli/services/drift_check.py"]
    n4["src/llm_wiki_cli/services/large_draft_preview.py"]
    n5["src/llm_wiki_cli/services/sync_guards.py"]
    n6["src/llm_wiki_cli/services/sync_runtime.py"]
    n7["src/llm_wiki_cli/services/sync_service.py"]
    n8["src/llm_wiki_cli/services/upgrade_runtime.py"]
    n9["src/llm_wiki_engine/path_policy.py"]
    n0 --> n6
    n0 --> n7
    n1 --> n7
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n3 --> n7
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n6 --> n3
    n6 --> n5
    n6 --> n7
    n7 --> n5
    n7 --> n9
    n8 --> n6
    n8 --> n7
    click n0 "../modules/api.md"
    click n1 "../modules/cli.md"
    click n2 "../modules/engine___init__.md"
    click n3 "../modules/drift_check.md"
    click n4 "../modules/large_draft_preview.md"
    click n5 "../modules/sync_guards.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_service.md"
    click n8 "../modules/upgrade_runtime.md"
    click n9 "../modules/path_policy.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [api](../modules/api.md) |
| Inbound | [cli](../modules/cli.md) |
| Inbound | [engine___init__](../modules/engine___init__.md) |
| Inbound | [drift_check](../modules/drift_check.md) |
| Inbound | [large_draft_preview](../modules/large_draft_preview.md) |
| Inbound | [sync_runtime](../modules/sync_runtime.md) |
| Inbound | [upgrade_runtime](../modules/upgrade_runtime.md) |
| Outbound | [sync_guards](../modules/sync_guards.md) |
| Outbound | [path_policy](../modules/path_policy.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SyncStatus](../entities/SyncStatus.md) | Type alias | 20 | `Literal['synced', 'up-to-date', 'no-change']` | — |
| [SyncRequest](../entities/sync_service_SyncRequest.md) | Class | 24 | — | One incremental sync of ``wiki_root`` from ``source_root``. |
| [SyncOutcome](../entities/SyncOutcome.md) | Class | 65 | — | What one sync did; human-readable progress went to the host streams. |
| [SyncError](../entities/SyncError.md) | Class | 89 | `Exception` | Sync stopped; ``exit_code`` is the status the CLI would exit with. |
| [SyncRequestError](../entities/SyncRequestError.md) | Class | 98 | `SyncError` | The request's options are invalid or contradict each other. |
| [SyncCheckRequest](../entities/SyncCheckRequest.md) | Class | 103 | — | A check or source-only preview of local committed Git input. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `uses_sync_check_options` | `(args: Any) -> bool` | — | — |
| `sync_check_request_from_args` | `(args: Any) -> SyncCheckRequest` | — | Refuse writing or unsupported options before resolving Git or helpers. |

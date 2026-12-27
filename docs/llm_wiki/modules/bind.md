# bind Module

**Path:** `integrations/wiki-integrity/drift/bind.py`

## Description

Resolve the protected caller's event in disposable, checkout-free Git storage.

## Imports

| Source | Symbols |
|--------|---------|
| `base64` | `base64` |
| `dataclasses` | `dataclass` |
| `json` | `json` |
| `llm_wiki_engine.validation` | `require_portable_relative_path` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `signal` | `signal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `time` | `monotonic` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["integrations/wiki-integrity/drift/bind.py"]
    n1["src/llm_wiki_engine/validation.py"]
    n0 --> n1
    click n0 "../modules/bind.md"
    click n1 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [validation](../modules/validation.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Incomplete](../entities/Incomplete.md) | 29 | `Exception` | Only fixed diagnostics are safe to send to the Actions log. |
| [Request](../entities/Request.md) | 96 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_require` | `(condition: object, reason: str, code: str = 'invalid-input') -> None` | — | — |
| `_run` | `(command: list[str], *, timeout: float, check: bool, **options) -> subprocess.CompletedProcess` | — | Cancel the isolated process group and reap its leader on timeout or cancellation. |
| `_sha` | `(value: str) -> str` | — | — |
| `_repository` | `(value: str) -> str` | — | — |
| `_event_document` | `(raw: bytes) -> dict` | — | — |
| `_request` | `() -> Request` | — | — |
| `_git` | `(directory: Path, *args: str, token: str = '') -> str` | — | — |
| `_contains` | `(directory: Path, commit: str, ancestor: str) -> bool` | — | A commit outside the fetched history is no ancestor either. |
| `_resolve` | `(directory: Path, request: Request, token: str) -> dict[str, str]` | — | — |
| `child_environment` | `(directory: Path) -> dict[str, str]` | — | Use a private HOME and never forward caller credentials, config or Python paths. |
| `_install` | `(directory: Path, env: dict[str, str], deadline: float) -> Path` | — | — |
| `_outputs` | `(values: dict[str, str]) -> None` | — | — |
| `_read_bounded` | `(path: Path, limit: int) -> str` | — | — |
| `_delivery_receipt` | `(directory: Path, status: int, output: Path, summary: Path) -> tuple[dict[str, str], str]` | — | — |
| `_analyze` | `(directory: Path, request: Request, bindings: dict[str, str], deadline: float) -> tuple[int, dict[str, str], str]` | — | — |
| `main` | `() -> int` | — | — |
| `cancelled` | `(_signal, _frame)` | — | — |

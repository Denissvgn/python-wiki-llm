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
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |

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
| [Incomplete](../entities/Incomplete.md) | 14 | `Exception` | Only fixed diagnostics are safe to send to the Actions log. |
| [Request](../entities/Request.md) | 33 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_require` | `(condition: object, reason: str, code: str = 'invalid-input') -> None` | — | — |
| `_sha` | `(value: str) -> str` | — | — |
| `_request` | `() -> Request` | — | — |
| `_git` | `(directory: Path, *args: str, token: str = '') -> str` | — | — |
| `_resolve` | `(directory: Path, request: Request, token: str) -> dict[str, str]` | — | — |
| `main` | `() -> int` | — | — |

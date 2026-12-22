# deliver Module

**Path:** `integrations/wiki-integrity/drift/deliver.py`

## Description

Run the installed drift provider and deliver only its checked, redacted report.

## Imports

| Source | Symbols |
|--------|---------|
| `argparse` | `argparse` |
| `json` | `json` |
| `llm_wiki_cli` | `llm_wiki_cli` |
| `llm_wiki_cli.services.drift_action` | `delivery_id` |
| `llm_wiki_cli.services.drift_render` | `render_drift_reports` |
| `llm_wiki_cli.services.drift_report` | `validate_drift_report` |
| `llm_wiki_engine` | `llm_wiki_engine` |
| `os` | `os` |
| `pathlib` | `Path` |
| `selectors` | `selectors` |
| `signal` | `signal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `time` | `monotonic` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["integrations/wiki-integrity/drift/deliver.py"]
    n1["src/llm_wiki_cli/__init__.py"]
    n2["src/llm_wiki_cli/services/drift_action.py"]
    n3["src/llm_wiki_cli/services/drift_render.py"]
    n4["src/llm_wiki_cli/services/drift_report.py"]
    n5["src/llm_wiki_engine/__init__.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n2 --> n3
    n2 --> n4
    n3 --> n4
    click n0 "../modules/deliver.md"
    click n1 "../modules/llm_wiki_cli___init__.md"
    click n2 "../modules/drift_action.md"
    click n3 "../modules/drift_render.md"
    click n4 "../modules/drift_report.md"
    click n5 "../modules/llm_wiki_engine___init__.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [llm_wiki_cli___init__](../modules/llm_wiki_cli___init__.md) |
| Outbound | [drift_action](../modules/drift_action.md) |
| Outbound | [drift_render](../modules/drift_render.md) |
| Outbound | [drift_report](../modules/drift_report.md) |
| Outbound | [llm_wiki_engine___init__](../modules/llm_wiki_engine___init__.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DriftDeliveryError](../entities/DriftDeliveryError.md) | 31 | `Exception` | Fixed errors safe to report without exposing provider output or caller data. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_remaining` | `(deadline: float) -> float` | — | — |
| `_stop` | `(process: subprocess.Popen) -> None` | — | — |
| `_capture` | `(command: list[str], *, cwd: Path, env: dict[str, str], deadline: float, limit: int) -> tuple[int, bytes]` | — | Bound the live bytes and time before allocating or decoding an envelope. |
| `_quiet` | `(command: list[str], *, cwd: Path, env: dict[str, str], deadline: float) -> None` | — | — |
| `_helper_languages` | `(binding: dict[str, str], repo: Path, env: dict[str, str], deadline: float) -> list[str]` | — | — |
| `_toolchain_paths` | `(directory: Path, toolchain: Path, program_env: dict[str, str]) -> None` | — | — |
| `_prepare_helpers` | `(binding: dict[str, str], repo: Path, env: dict[str, str], deadline: float) -> Path` | — | — |
| `_strict_json` | `(raw: bytes) -> dict` | — | — |
| `_validate` | `(document: dict, status: int, binding: dict[str, str]) -> None` | — | — |
| `_outputs` | `(document: dict) -> dict[str, str]` | — | — |
| `_write_outputs` | `(output: Path, values: dict[str, str]) -> None` | — | — |
| `_safe_report` | `(raw: bytes, status: int, binding: dict[str, str])` | — | — |
| `_deliver` | `(raw: bytes, status: int, binding: dict[str, str], *, runner: Path, output: Path, summary: Path) -> int` | — | — |
| `_installed_provider` | `() -> None` | — | — |
| `main` | `() -> int` | — | — |
| `cancelled` | `(_signal, _frame)` | — | — |

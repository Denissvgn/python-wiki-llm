# context_metadata_export Module

**Path:** `src/llm_wiki_cli/services/context_metadata_export.py`

## Description

Verify and explicitly export compact context source metadata.

## Imports

| Source | Symbols |
|--------|---------|
| `..api_types` | `ContextMetadataDetails` |
| `.context_budget` | `assert_budget_read_unchanged`, `capture_budget_read`, `compact_packet_basis` |
| `.context_packet_builder` | `captured_source_priorities` |
| `.helper_runtime` | `helper_operation` |
| `.publication_snapshot` | `assert_bootstrap_output_excluded` |
| `__future__` | `annotations` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `compact_line_bytes` |
| `llm_wiki_engine.context_budget_format` | `BudgetedContextResponseError`, `validate_budgeted_context_response` |
| `llm_wiki_engine.contracts` | `CONTEXT_COMPACT_PROTOCOL_VERSION` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_private_bytes` |
| `llm_wiki_engine.path_policy` | `DEFAULT_WIKI_DIR` |
| `llm_wiki_engine.source_metadata` | `recover_source_metadata` |
| `llm_wiki_engine.source_selection` | `SOURCE_SELECTION_PATH` |
| `os` | `os` |
| `pathlib` | `Path` |
| `stat` | `stat` |
| `typing` | `Any`, `cast` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/context_metadata_export.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/context_metadata_export.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (2) |
| Outbound | `src` (12) |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ContextMetadataDriftError](../entities/ContextMetadataDriftError.md) | 36 | `ValueError` | The live capture differs from the packet's committed basis. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_read_envelope` | `(path: Path) -> dict[str, Any]` | — | — |
| `_output_path` | `(path: str \| Path) -> Path` | — | — |
| `_within` | `(path: Path, root: Path) -> bool` | — | — |
| `export_context_metadata` | `(input_path: str \| Path, output_path: str \| Path, *, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, allow_external_src: bool = False, source_selection: str \| Path \| None = None) -> ContextMetadataDetails` | — | Recover and atomically write a new private detail record. |
| `run` | `(args) -> None` | — | — |

# ts_extractor Module

**Path:** `src/llm_wiki_cli/extractors/ts_extractor.py`

## Description

TypeScript AST extractor for agent-wiki-cli.

Implements :class:`~llm_wiki_cli.extractors.ExtractorProtocol` by delegating
to a bundled Node.js script (``ts_scripts/extract.js``) that uses ``ts-morph``
for TypeScript AST traversal.

Requirements
------------
* Node.js (``node``) on PATH.
* TypeScript dependencies prepared with ``llm-wiki prepare-extractors``.

The diagnostic helper can return parser-produced empty records through explicit
retention arguments. Syntax diagnostics reject recovered partial ASTs before
inventory emission. Absolute helper record paths are joined with relative path
outcomes under the actual source root; aliases outside that root cannot claim
an empty source record.

## Imports

| Source | Symbols |
|--------|---------|
| `..services.extractor_helpers` | `ENV_EXTRACTOR_TIMEOUT`, `extractor_timeout_seconds`, `get_prepared_typescript_root`, `missing_helper_message`, `resolve_helper_cache_root` |
| `..services.helper_runtime` | `current_helper_operation`, `pinned_helper`, `pinned_helper` |
| `.common` | `TYPESCRIPT_FAMILY_EXTENSIONS`, `chunk_source_files_for_cli`, `discover_source_files`, `filter_bundled_inventory`, `inventory_language_for_path` |
| `.native_diagnostics` | `_unique_object` |
| `__future__` | `annotations` |
| `json` | `json` |
| `llm_wiki_engine.host` | `HostCapabilityError`, `current_host` |
| `pathlib` | `Path`, `PurePath` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/extractors/common.py"]
    n1["src/llm_wiki_cli/extractors/native_diagnostics.py"]
    n2["src/llm_wiki_cli/extractors/ts_extractor.py"]
    n3["src/llm_wiki_cli/services/extractor_helpers.py"]
    n4["src/llm_wiki_cli/services/helper_runtime.py"]
    n5["src/llm_wiki_engine/host.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n3 --> n4
    n3 --> n5
    n4 --> n3
    click n0 "../modules/common.md"
    click n1 "../modules/native_diagnostics.md"
    click n2 "../modules/ts_extractor.md"
    click n3 "../modules/extractor_helpers.md"
    click n4 "../modules/helper_runtime.md"
    click n5 "../modules/host.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [common](../modules/common.md) |
| Outbound | [native_diagnostics](../modules/native_diagnostics.md) |
| Outbound | [extractor_helpers](../modules/extractor_helpers.md) |
| Outbound | [helper_runtime](../modules/helper_runtime.md) |
| Outbound | [host](../modules/host.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TypeScriptExtractor](../entities/TypeScriptExtractor.md) | 93 | — | Extractor for TypeScript source files using a Node.js/ts-morph subprocess. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_named_declarations` | `(items) -> bool` | — | — |
| `_diagnostic_records` | `(payload: dict, paths: list[str], root: PurePath) -> tuple[dict, dict]` | — | Bind sparse helper results to selected paths, including valid omissions. |

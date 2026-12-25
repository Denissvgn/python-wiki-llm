# drift_admission Module

**Path:** `src/llm_wiki_cli/services/drift_admission.py`

## Description

Reconcile a cold drift capture against the selected paths and helper batches.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors.common` | `GENERATED_JAVASCRIPT_BUNDLE_LANGUAGE`, `chunk_source_files_for_cli`, `inventory_language_for_path` |
| `..extractors.native_diagnostics` | `_unique_object` |
| `.api_contracts` | `_OPENAPI_INPUT_LIMIT` |
| `.drift_evidence` | `Collector` |
| `.extraction_service` | `ExtractorStatus`, `InventoryResult` |
| `.extractor_registry` | `EXTRACTOR_REGISTRY` |
| `.helper_runtime` | `required_helper_languages` |
| `.source_snapshot` | `KNOWN_UNSUPPORTED_LANGUAGE_EXTENSIONS`, `SourceSnapshot`, `format_unsupported_source_summary` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass`, `replace` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `compact_bytes` |
| `math` | `math` |
| `pathlib` | `Path`, `PurePosixPath` |
| `subprocess` | `subprocess` |
| `time` | `time` |
| `types` | `MappingProxyType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_admission.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_admission.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (6) |
| Outbound | `src` (9) |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PathOutcome](../entities/PathOutcome.md) | 45 | — | — |
| [Admission](../entities/Admission.md) | 67 | — | One outcome for every requested path, including every absent response. |
| [CaptureBudget](../entities/CaptureBudget.md) | 186 | — | Charge all Git reads, preparation and repeated helper runs to one deadline. |
| [ExtractionPlan](../entities/drift_admission_ExtractionPlan.md) | 267 | — | Compare actual invocations and per-path diagnostics with the cold plan. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `named_paths` | `(paths: Iterable[str], limit: int = 5) -> str` | — | — |
| `spec_outcomes` | `(root: Path, files: Mapping[str, str], required: tuple[str, ...]) -> Mapping[str, PathOutcome]` | — | Admit bytes from the verified Git tree. Parsing belongs to the API rule. |
| `_named_declarations` | `(records) -> bool` | — | — |
| `_validate_typescript_batch` | `(output: str, root: Path, paths: list[str]) -> None` | — | Require the diagnostic protocol before the TS adapter merges inventories. |

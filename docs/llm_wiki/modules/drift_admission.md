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
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |
| `time` | `time` |
| `types` | `MappingProxyType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/extractors/common.py"]
    n1["src/llm_wiki_cli/extractors/native_diagnostics.py"]
    n2["src/llm_wiki_cli/services/api_contracts.py"]
    n3["src/llm_wiki_cli/services/drift_admission.py"]
    n4["src/llm_wiki_cli/services/drift_evidence.py"]
    n5["src/llm_wiki_cli/services/drift_python.py"]
    n6["src/llm_wiki_cli/services/drift_snapshots.py"]
    n7["src/llm_wiki_cli/services/extraction_service.py"]
    n8["src/llm_wiki_cli/services/extractor_registry.py"]
    n9["src/llm_wiki_cli/services/helper_runtime.py"]
    n10["src/llm_wiki_cli/services/source_snapshot.py"]
    n11["src/llm_wiki_engine/canonical_json.py"]
    n1 --> n0
    n2 --> n10
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n3 --> n11
    n4 --> n11
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n10
    n5 --> n11
    n6 --> n3
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n7 --> n0
    n7 --> n2
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n9 --> n8
    n9 --> n10
    n10 --> n0
    n10 --> n8
    click n0 "../modules/common.md"
    click n1 "../modules/native_diagnostics.md"
    click n2 "../modules/api_contracts.md"
    click n3 "../modules/drift_admission.md"
    click n4 "../modules/drift_evidence.md"
    click n5 "../modules/drift_python.md"
    click n6 "../modules/drift_snapshots.md"
    click n7 "../modules/extraction_service.md"
    click n8 "../modules/extractor_registry.md"
    click n9 "../modules/helper_runtime.md"
    click n10 "../modules/source_snapshot.md"
    click n11 "../modules/canonical_json.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_python](../modules/drift_python.md) |
| Inbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [common](../modules/common.md) |
| Outbound | [native_diagnostics](../modules/native_diagnostics.md) |
| Outbound | [api_contracts](../modules/api_contracts.md) |
| Outbound | [drift_evidence](../modules/drift_evidence.md) |
| Outbound | [extraction_service](../modules/extraction_service.md) |
| Outbound | [extractor_registry](../modules/extractor_registry.md) |
| Outbound | [helper_runtime](../modules/helper_runtime.md) |
| Outbound | [source_snapshot](../modules/source_snapshot.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PathOutcome](../entities/PathOutcome.md) | 38 | — | — |
| [Admission](../entities/Admission.md) | 55 | — | One outcome for every requested path, including every absent response. |
| [CaptureBudget](../entities/CaptureBudget.md) | 144 | — | Charge all Git reads, preparation and repeated helper runs to one deadline. |
| [ExtractionPlan](../entities/drift_admission_ExtractionPlan.md) | 225 | — | Compare actual invocations and per-path diagnostics with the cold plan. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `spec_outcomes` | `(root: Path, files: Mapping[str, str], required: tuple[str, ...]) -> Mapping[str, PathOutcome]` | — | Admit bytes from the verified Git tree. Parsing belongs to the API rule. |
| `_named_declarations` | `(records) -> bool` | — | — |
| `_validate_typescript_batch` | `(output: str, root: Path, paths: list[str]) -> None` | — | Require the diagnostic protocol before the TS adapter merges inventories. |

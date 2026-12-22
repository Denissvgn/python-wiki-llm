# flow_inspection Module

**Path:** `src/llm_wiki_cli/services/flow_inspection.py`

## Description

Opt-in, job-local inspection of a captured static call graph.

The legacy trace has its own ordering and limits. Here breadth-first expansion
gives every owner its shortest root-relative distance. Each incoming call site
is still emitted, including duplicate edges and edges that close cycles.
Inspection never recovers discarded collector observations or proves dispatch.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors.common` | `inventory_language_for_path` |
| `.analysis_capture` | `_CapturedAnalysis` |
| `.entrypoints` | `build_flow_context` |
| `.extraction_service` | `ExtractorStatus`, `InventoryResult`, `_caller_components` |
| `.extractor_registry` | `EXTRACTOR_REGISTRY` |
| `.flow_followup` | `validate_request` |
| `.inventory_cache` | `provider_inputs` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `deque` |
| `collections.abc` | `Iterator` |
| `dataclasses` | `asdict`, `dataclass`, `field`, `replace` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `CHUNK_BYTES`, `canonical_chunks`, `compact_bytes`, `sha256_digest` |
| `llm_wiki_engine.immutable` | `freeze` |
| `llm_wiki_engine.knowledge_evidence` | `is_valid_sha256` |
| `llm_wiki_engine.query_request_format` | `DocumentationQueryError` |
| `time` | `monotonic_ns` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/flow_inspection.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/flow_inspection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (2) |
| Outbound | `src` (11) |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [FlowInspectionProfile](../entities/FlowInspectionProfile.md) | 40 | — | Trusted inspection settings. No overrides are read from project files. |
| [_InspectionWalk](../entities/InspectionWalk.md) | 74 | — | — |
| [FlowInspectionJob](../entities/FlowInspectionJob.md) | 153 | — | One bounded index, one active walk. Starting any root discards its predecessor. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_declarations` | `(inventory: dict) -> Iterator[tuple[_Owner, int]]` | — | Use the resolver's coordinates, including Go receivers and guards. |
| `_producer_scope` | `(receipt: object, capture: dict) -> tuple[dict[str, str], dict[str, str]]` | — | Reconcile selected files with issued analysis roles before issuing a cursor. |

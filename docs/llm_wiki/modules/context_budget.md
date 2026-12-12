# context_budget Module

**Path:** `src/llm_wiki_cli/services/context_budget.py`

## Description

Implements opt-in v3 budgets for the complete emitted JSON, Markdown, or packet
representation, including metadata and omission evidence. It progressively
reduces whole source entries and reports `cannot-fit` when required evidence
alone exceeds the budget. Accounting identifies the host-supplied counter and
excludes host chat framing.

Context construction reuses one captured source/wiki read, retains explicit
change provenance, and revalidates that basis before returning the rendered
result. Exact mode requires a trusted exact counter; estimated mode labels its
weaker accounting explicitly.

Packet fitting measures internal candidates before applying final wire limits,
then independently validates the selected packet and complete-output accounting.
The built-in UTF-8 estimator can skip full rendering when the unchanged source
JSON fragment alone already exceeds the entire delivery allowance. Custom and
exact counters retain full-render fitting without assuming monotonic token cost.

The CLI adapter handles typed ordinary-authority refusal through the shared packet error renderer. It emits the same bounded cause/recovery requirements on stderr, leaves stdout and existing output files untouched, and performs no repair or fallback promotion. This failure remains distinct from a valid result that cannot fit its budget.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `context_service`, `context_packet_builder` |
| `.change_selection` | `affected_page_map`, `changes_from_args`, `select_changes` |
| `.token_counting` | `EstimatedCounter`, `LocalTokenizerCounter`, `TokenCounter` |
| `__future__` | `annotations` |
| `contextlib` | `nullcontext` |
| `copy` | `copy` |
| `dataclasses` | `dataclass`, `replace` |
| `json` | `json` |
| `llm_wiki_engine` | `context_packet` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `compact_text`, `sha256_digest` |
| `llm_wiki_engine.context_budget_format` | `validate_budgeted_context_response` |
| `llm_wiki_engine.context_request_format` | `budget_request_identity`, `portable_path`, `validate_budget_request`, `validate_changes` |
| `llm_wiki_engine.contracts` | `CONTEXT_BUDGET_PROTOCOL_VERSION`, `CONTEXT_COMPACT_PROTOCOL_VERSION`, `CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION` |
| `llm_wiki_engine.host` | `emit` |
| `llm_wiki_engine.io` | `write_text_output`, `write_utf8_stdout` |
| `llm_wiki_engine.path_policy` | `DEFAULT_WIKI_DIR` |
| `llm_wiki_engine.request_json` | `_pairs`, `_constant` |
| `llm_wiki_engine.source_metadata` | `SourceMetadataProjection`, `changes_digest` |
| `typing` | `Any`, `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/context_budget.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/context_budget.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (7) |
| Outbound | `src` (14) |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [BudgetedContext](../entities/BudgetedContext.md) | 40 | — | — |
| [_JointSelection](../entities/JointSelection.md) | 109 | — | Spend one budget across whole native groups and source detail. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `refusal_diagnostics` | `(payload, request, counter, accounting, *, policy)` | — | Describe a rejected candidate without emitting source or native rows. |
| `_accounted_render` | `(render, accounting, counter)` | — | — |
| `_compact_response` | `(payload, request, warnings, projection)` | — | Project only retained evidence before creating the receipt and packet ID. |
| `fit_payload` | `(payload, request, warnings, counter, *, packet_renderer = None, changes = None, envelope_renderer = None, freshness_rank_by_source = None, source_json_lower_bound = False, broad_refusal_diagnostics = False, joint_native_source = False, compact_basis = None)` | — | Select whole source entries; keep all enrichment and omission evidence. |
| `capture_budget_read` | `(src_dir, wiki_dir, request, *, allow_external_src = False, source_selection = None) -> tuple[packet_builder.CapturedContextRead, dict[str, Any]]` | — | Resolve the normalized request's effective changes in a single guarded read. |
| `compact_packet_basis` | `(captured: packet_builder.CapturedContextRead, request: Mapping[str, Any], changes: Mapping[str, Any], counter_id: str) -> dict[str, Any]` | — | Compute the same selection and snapshot binding for fitting and recovery. |
| `assert_budget_read_unchanged` | `(captured: packet_builder.CapturedContextRead) -> None` | — | Recheck the live inputs after computing all output, before delivery. |
| `build_budgeted_context` | `(src_dir = '.', wiki_dir = DEFAULT_WIKI_DIR, request = None, *, counter: TokenCounter \| None = None, allow_external_src = False, source_selection = None) -> BudgetedContext` | — | — |
| `_refusal_envelope` | `(protocol, result)` | — | — |
| `validate_budgeted_context` | `(rendered: str, request: Mapping[str, Any], *, counter: TokenCounter) -> dict[str, Any]` | — | Independently validate the outer binding, packet and emitted count. |
| `run` | `(args, request = None)` | — | — |

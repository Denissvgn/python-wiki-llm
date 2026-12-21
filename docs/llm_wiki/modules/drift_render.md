# drift_render Module

**Path:** `src/llm_wiki_cli/services/drift_render.py`

## Description

Render a validated read-only drift report for machines, people and CI.

## Imports

| Source | Symbols |
|--------|---------|
| `.drift_report` | `build_drift_report`, `validate_drift_report` |
| `.impact` | `ANNOTATION_LIMIT`, `SUMMARY_BYTES`, `_escape_command` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Iterator` |
| `dataclasses` | `dataclass` |
| `itertools` | `islice` |
| `llm_wiki_engine.canonical_json` | `indented_line_text` |
| `llm_wiki_engine.redaction` | `REDACTED_CREDENTIAL`, `redact_credentials` |
| `llm_wiki_engine.validation` | `require_portable_relative_path` |
| `string` | `punctuation` |
| `unicodedata` | `category` |
| `urllib.parse` | `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_check.py"]
    n1["src/llm_wiki_cli/services/drift_render.py"]
    n2["src/llm_wiki_cli/services/drift_report.py"]
    n3["src/llm_wiki_cli/services/impact.py"]
    n4["src/llm_wiki_engine/canonical_json.py"]
    n5["src/llm_wiki_engine/redaction.py"]
    n6["src/llm_wiki_engine/validation.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n4
    n2 --> n6
    click n0 "../modules/drift_check.md"
    click n1 "../modules/drift_render.md"
    click n2 "../modules/drift_report.md"
    click n3 "../modules/impact.md"
    click n4 "../modules/canonical_json.md"
    click n5 "../modules/redaction.md"
    click n6 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_check](../modules/drift_check.md) |
| Outbound | [drift_report](../modules/drift_report.md) |
| Outbound | [impact](../modules/impact.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |
| Outbound | [redaction](../modules/redaction.md) |
| Outbound | [validation](../modules/validation.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DriftRenderings](../entities/DriftRenderings.md) | 40 | — | Delivery formats and the exit to use after writing the selected output. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_strings` | `(value: object) -> Iterator[str]` | — | — |
| `_replace_fields` | `(fields: dict, replacements: dict[str, str]) -> dict` | — | — |
| `_replace` | `(value: object, replacements: dict[str, str]) -> object` | — | — |
| `_redact_fields` | `(fields: dict, paths: set[str]) -> tuple[dict, bool]` | — | — |
| `_redacted_report` | `(report: dict) -> tuple[dict, bool]` | — | Redact credential patterns without merging distinct evidence identities. |
| `_clip` | `(text: str, limit: int, suffix: str = '…') -> str` | — | — |
| `_printable` | `(value: str, *, command: bool = False) -> str` | — | — |
| `_md` | `(value) -> str` | — | — |
| `_gap` | `(row: dict, text) -> str` | — | — |
| `_finding` | `(row: dict, text) -> str` | — | — |
| `_counts` | `(total: int, shown: int, limit: int) -> dict` | — | — |
| `_status` | `(report: dict) -> str` | — | — |
| `_baseline_gap` | `(report: dict) -> str \| None` | — | — |
| `_events` | `(report: dict)` | — | — |
| `_annotation` | `(severity: str, title: str, message: str, path: str \| None = None) -> str` | — | — |
| `_clip_escaped` | `(text: str, limit: int) -> str` | — | — |
| `_annotation_field` | `(value) -> str` | — | — |
| `_annotations` | `(report: dict, required_gaps: list[dict], optional_gaps: list[dict], blocking: list[dict], other: list[dict], baseline_gap: str \| None, json_link: str \| None) -> tuple[str, dict]` | — | — |
| `_detail_rows` | `(report: dict) -> Iterator[str]` | — | — |
| `_markdown` | `(report: dict, required_gaps: list[dict], optional_gaps: list[dict], findings: list[dict], baseline_gap: str \| None, annotation_counts: dict, json_link: str \| None, redacted: bool) -> tuple[str, dict]` | — | — |
| `_portable_path` | `(path: str) -> str` | — | — |
| `render_drift_reports` | `(report: dict, *, json_report_path: str \| None = None) -> DriftRenderings` | — | Return all delivery formats without touching the checkout. |

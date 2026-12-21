# drift_report Module

**Path:** `src/llm_wiki_cli/services/drift_report.py`

## Description

Build and verify deterministic read-only drift reports from supplied evidence.

The producer supplies normalized facts and the complete trusted rule roster.
This contract checks internal consistency. A digest neither authenticates the
producer nor authorizes a write.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `copy` | `deepcopy` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `sha256_digest` |
| `llm_wiki_engine.validation` | `require_exact_fields`, `require_nonnegative_int`, `require_portable_relative_path`, `require_sha256`, `require_trimmed_text` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_check.py"]
    n1["src/llm_wiki_cli/services/drift_facts.py"]
    n2["src/llm_wiki_cli/services/drift_history.py"]
    n3["src/llm_wiki_cli/services/drift_ownership.py"]
    n4["src/llm_wiki_cli/services/drift_render.py"]
    n5["src/llm_wiki_cli/services/drift_report.py"]
    n6["src/llm_wiki_engine/canonical_json.py"]
    n7["src/llm_wiki_engine/validation.py"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n1 --> n5
    n1 --> n7
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n1
    n3 --> n5
    n3 --> n7
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n5 --> n6
    n5 --> n7
    click n0 "../modules/drift_check.md"
    click n1 "../modules/drift_facts.md"
    click n2 "../modules/drift_history.md"
    click n3 "../modules/drift_ownership.md"
    click n4 "../modules/drift_render.md"
    click n5 "../modules/drift_report.md"
    click n6 "../modules/canonical_json.md"
    click n7 "../modules/validation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_check](../modules/drift_check.md) |
| Inbound | [drift_facts](../modules/drift_facts.md) |
| Inbound | [drift_history](../modules/drift_history.md) |
| Inbound | [drift_ownership](../modules/drift_ownership.md) |
| Inbound | [drift_render](../modules/drift_render.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |
| Outbound | [validation](../modules/validation.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_require` | `(condition: object, message: str) -> None` | — | — |
| `_fields` | `(value: Any, name: str, *keys: str) -> None` | — | — |
| `_text` | `(value: Any, name: str) -> None` | — | — |
| `_count` | `(value: Any, name: str) -> None` | — | — |
| `_fingerprint` | `(value: Any, name: str) -> None` | — | — |
| `_path` | `(value: Any, name: str) -> None` | — | — |
| `_digest` | `(value: object) -> str` | — | — |
| `_labels` | `(values: list[str], name: str) -> list[str]` | — | — |
| `_comparison` | `(inputs: dict) -> None` | — | — |
| `_limit` | `(value: Any) -> None` | — | — |
| `_rules` | `(rules: dict, *, require_collectors: bool = False) -> dict` | — | Canonicalize the trusted plan independently of collector responses. |
| `_coverage` | `(rows: list[dict], rules: dict) -> list[dict]` | — | — |
| `_findings` | `(rows: list[dict], rules: dict, coverage: list[dict]) -> list[dict]` | — | — |
| `_outcome` | `(comparison: dict, rules: dict, coverage: list[dict], findings: list[dict]) -> tuple[str, int]` | — | — |
| `_supplementary` | `(writer: dict, display: dict, runtime: dict, exit_code: int) -> None` | — | — |
| `build_drift_report` | `(*, comparison: dict, rules: dict, coverage: list[dict], findings: list[dict], limitations: list[str], fallbacks: list[str], writer: dict, display: dict, runtime: dict) -> dict[str, Any]` | — | Derive stable IDs, ordering and the decision. Supply findings without IDs. |
| `validate_drift_report` | `(document: object, *, trusted_rules: dict \| None = None) -> None` | — | Check internal consistency and optionally bind every rule to an external plan. |

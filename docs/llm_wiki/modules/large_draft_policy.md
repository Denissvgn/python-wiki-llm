# large_draft_policy Module

**Path:** `src/llm_wiki_cli/services/large_draft_policy.py`

## Description

Private size policy for review. No result grants authority to write.

## Imports

| Source | Symbols |
|--------|---------|
| `.sync_guards` | `SyncGuard`, `SyncGuardPlan`, `size_guards` |
| `__future__` | `annotations` |
| `dataclasses` | `dataclass`, `replace` |
| `llm_wiki_engine.request_json` | `parse_request` |
| `typing` | `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/large_draft_policy.py"]
    n1["src/llm_wiki_cli/services/large_draft_preview.py"]
    n2["src/llm_wiki_cli/services/sync_guards.py"]
    n3["src/llm_wiki_engine/request_json.py"]
    n0 --> n2
    n0 --> n3
    n1 --> n0
    n1 --> n2
    click n0 "../modules/large_draft_policy.md"
    click n1 "../modules/large_draft_preview.md"
    click n2 "../modules/sync_guards.md"
    click n3 "../modules/request_json.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [large_draft_preview](../modules/large_draft_preview.md) |
| Outbound | [sync_guards](../modules/sync_guards.md) |
| Outbound | [request_json](../modules/request_json.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SizeAssessment](../entities/SizeAssessment.md) | 69 | — | A draft-review outcome still needs independent validation and merge review. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_ceilings` | `(fields: dict) -> dict[str, int]` | — | — |
| `parse_size_policy` | `(raw: bytes \| None) -> dict[str, int] \| None` | — | Return reviewed limits keyed by guard, or None for the default hold. |
| `_output_guards` | `(markdown: int, size: int) -> tuple[SyncGuard, SyncGuard]` | — | — |
| `_known_measurements` | `(plan: SyncGuardPlan) -> bool` | — | Only a complete ordinary sync has a supported v1 numeric exception. |
| `_assess` | `(plan: SyncGuardPlan, policy: bytes \| None, host_limits: dict[str, int], *, bookkeeping_only: bool) -> SizeAssessment` | — | Classify fresh internal measurements. Preserve simultaneous reasons. |

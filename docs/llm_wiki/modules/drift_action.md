# drift_action Module

**Path:** `src/llm_wiki_cli/services/drift_action.py`

## Description

Private installed provider for a read-only, revision-bound GitHub Action.

## Imports

| Source | Symbols |
|--------|---------|
| `.change_selection` | `select_diff_range` |
| `.drift_check` | `_gap`, `_trusted_helpers` |
| `.drift_ownership` | `AcceptedPolicy`, `Change`, `evaluate_ownership` |
| `.drift_render` | `render_drift_reports` |
| `.drift_report` | `build_drift_report` |
| `.drift_snapshots` | `DriftInputError`, `open_drift_snapshots` |
| `__future__` | `annotations` |
| `argparse` | `argparse` |
| `dataclasses` | `asdict`, `dataclass`, `fields` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json` |
| `pathlib` | `Path` |
| `re` | `re` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["integrations/wiki-integrity/drift/deliver.py"]
    n1["src/llm_wiki_cli/services/change_selection.py"]
    n2["src/llm_wiki_cli/services/drift_action.py"]
    n3["src/llm_wiki_cli/services/drift_check.py"]
    n4["src/llm_wiki_cli/services/drift_ownership.py"]
    n5["src/llm_wiki_cli/services/drift_render.py"]
    n6["src/llm_wiki_cli/services/drift_report.py"]
    n7["src/llm_wiki_cli/services/drift_snapshots.py"]
    n8["src/llm_wiki_engine/knowledge_evidence.py"]
    n0 --> n2
    n0 --> n5
    n0 --> n6
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n4 --> n1
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n5 --> n6
    n7 --> n1
    click n0 "../modules/deliver.md"
    click n1 "../modules/change_selection.md"
    click n2 "../modules/drift_action.md"
    click n3 "../modules/drift_check.md"
    click n4 "../modules/drift_ownership.md"
    click n5 "../modules/drift_render.md"
    click n6 "../modules/drift_report.md"
    click n7 "../modules/drift_snapshots.md"
    click n8 "../modules/knowledge_evidence.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [deliver](../modules/deliver.md) |
| Outbound | [change_selection](../modules/change_selection.md) |
| Outbound | [drift_check](../modules/drift_check.md) |
| Outbound | [drift_ownership](../modules/drift_ownership.md) |
| Outbound | [drift_render](../modules/drift_render.md) |
| Outbound | [drift_report](../modules/drift_report.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [knowledge_evidence](../modules/knowledge_evidence.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Event](../entities/Event.md) | 24 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `delivery_id` | `(**event: str) -> str` | — | Correlate the response with the caller's exact event, including the policy tip. |
| `_compare` | `(repo: Path, event: _Event, cache: Path \| None) -> dict` | — | — |
| `_unavailable` | `(event: _Event, error: BaseException) -> dict` | — | — |
| `main` | `(argv: list[str] \| None = None) -> int` | — | — |

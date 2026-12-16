# impact Module

**Path:** `src/llm_wiki_cli/services/impact.py`

## Description

Builds deterministic advisory impact from selected paths and captured candidate
source/wiki coverage. Reports direct page mappings, static dependency edges,
API operation hints, and explicit unknown coverage for deleted sources without
retained provenance. Equivalent change inputs share the same coverage analysis.

GitHub output is limited to fifty annotations and the Markdown summary to
64 KiB, with omissions recorded. Integrity and API compatibility verdicts remain
separate checks.

Excluded-only impact carries an explicit review_scope and not-evaluated
dependency/contract bases; empty arrays do not establish no impact or accurate
wiki coverage. Mixed and selected requests retain full inventory/graph
requirements. Scope counts, bounded metadata rows and source-snapshot cost
remain distinct from findings and annotation bounds.

## Imports

| Source | Symbols |
|--------|---------|
| `.api_contracts` | `build_static_api_contracts` |
| `.change_selection` | `_git`, `patch_paths`, `source_relative_paths` |
| `.dependencies` | `build_dependency_graph` |
| `.review_service` | `build_analysis`, `_is_dependency_path` |
| `.source_snapshot` | `source_snapshot_matches_current_files` |
| `__future__` | `annotations` |
| `dataclasses` | `asdict` |
| `hashlib` | `hashlib` |
| `html` | `html` |
| `json` | `json` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/commands/review_cmd.py"]
    n1["src/llm_wiki_cli/services/api_contracts.py"]
    n2["src/llm_wiki_cli/services/change_selection.py"]
    n3["src/llm_wiki_cli/services/dependencies.py"]
    n4["src/llm_wiki_cli/services/drift_render.py"]
    n5["src/llm_wiki_cli/services/impact.py"]
    n6["src/llm_wiki_cli/services/review_service.py"]
    n7["src/llm_wiki_cli/services/source_snapshot.py"]
    n8["src/llm_wiki_engine/layout.py"]
    n0 --> n2
    n0 --> n5
    n0 --> n6
    n1 --> n7
    n3 --> n7
    n4 --> n5
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n6 --> n2
    n6 --> n7
    click n0 "../modules/review_cmd.md"
    click n1 "../modules/api_contracts.md"
    click n2 "../modules/change_selection.md"
    click n3 "../modules/services_dependencies.md"
    click n4 "../modules/drift_render.md"
    click n5 "../modules/impact.md"
    click n6 "../modules/review_service.md"
    click n7 "../modules/source_snapshot.md"
    click n8 "../modules/layout.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [review_cmd](../modules/review_cmd.md) |
| Inbound | [drift_render](../modules/drift_render.md) |
| Outbound | [api_contracts](../modules/api_contracts.md) |
| Outbound | [change_selection](../modules/change_selection.md) |
| Outbound | [services_dependencies](../modules/services_dependencies.md) |
| Outbound | [review_service](../modules/review_service.md) |
| Outbound | [source_snapshot](../modules/source_snapshot.md) |
| Outbound | [layout](../modules/layout.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `build_impact` | `(diff_text: str = '', *, src_dir = '.', wiki_dir = DEFAULT_LAYOUT.wiki_dir, changes = None, source_selection = None, helper_cache_dir = None) -> dict` | — | — |
| `_cell` | `(value, limit = 512)` | — | — |
| `render_summary` | `(impact: dict) -> str` | — | — |
| `_escape_command` | `(value: str, *, property = False) -> str` | — | — |
| `render_github` | `(impact: dict) -> str` | — | — |

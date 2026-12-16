# PageKind

**Location:** `src/llm_wiki_engine/wiki_surface.py:41`
**Kind:** Enum
**Bases:** `str`, `Enum`
**Module:** [wiki_surface](../modules/wiki_surface.md)

## Description

_Auto-generated from `PageKind` in `src/llm_wiki_engine/wiki_surface.py`._

## Attributes

| Name | Declared value | Description |
|------|-------|-------------|
| `INDEX` | `'index'` | — |
| `LOG` | `'log'` | — |
| `ENTITIES` | `'entities'` | — |
| `MODULES` | `'modules'` | — |
| `WORKFLOWS` | `'workflows'` | — |
| `GUIDES` | `'guides'` | — |
| `FLOWS` | `'flows'` | — |
| `INFRASTRUCTURE` | `'infrastructure'` | — |
| `API_CONTRACTS` | `'api-contracts'` | — |
| `DEPENDENCIES` | `'dependencies'` | — |
| `LOAD_ORDER` | `'load-order'` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageKind (src/llm_wiki_engine/wiki_surface.py)"]
    n1["Enum"]
    n2["str"]
    n3["_status_label (src/llm_wiki_cli/commands/status_cmd.py)"]
    n4["_render_page (src/llm_wiki_cli/services/bootstrap_runtime.py)"]
    n5["src/llm_wiki_cli/services/documentation_worklist.py"]
    n6["PageTarget.kind (src/llm_wiki_cli/services/drift_mapping.py)"]
    n7["_sections (src/llm_wiki_cli/services/drift_owners.py)"]
    n8["src/llm_wiki_cli/services/drift_views.py"]
    n9["src/llm_wiki_cli/services/historical_release.py"]
    n10["selected_pages (src/llm_wiki_cli/services/historical_retirement.py)"]
    n11["src/llm_wiki_cli/services/knowledge_generation.py"]
    n12["src/llm_wiki_cli/services/knowledge_projection.py"]
    n13["src/llm_wiki_cli/services/lint_service.py"]
    n0 --> n1
    n0 --> n2
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/wiki_surface.md"
    click n3 "../modules/status_cmd.md"
    click n4 "../modules/bootstrap_runtime.md"
    click n5 "../modules/documentation_worklist.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/drift_owners.md"
    click n8 "../modules/drift_views.md"
    click n9 "../modules/historical_release.md"
    click n10 "../modules/historical_retirement.md"
    click n11 "../modules/knowledge_generation.md"
    click n12 "../modules/knowledge_projection.md"
    click n13 "../modules/lint_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_surface](../modules/wiki_surface.md) | 0 | `API_CONTRACTS`, `DEPENDENCIES`, `ENTITIES`, `FLOWS`, `GUIDES`, `INDEX`, `INFRASTRUCTURE`, `LOAD_ORDER`, `LOG`, `MODULES`, `WORKFLOWS` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Enum` | — |
| Base | `str` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_status_label` | type_reference | [status_cmd](../modules/status_cmd.md) | — |
| `_render_page` | type_reference | [bootstrap_runtime](../modules/bootstrap_runtime.md) | — |
| `documentation_worklist` | import | [documentation_worklist](../modules/documentation_worklist.md) | — |
| `PageTarget.kind` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |
| `PageTarget.kind` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_sections` | type_reference | [drift_owners](../modules/drift_owners.md) | — |
| `drift_views` | import | [drift_views](../modules/drift_views.md) | — |
| `historical_release` | import | [historical_release](../modules/historical_release.md) | — |
| `selected_pages` | call | [historical_retirement](../modules/historical_retirement.md) | 1 |
| `knowledge_generation` | import | [knowledge_generation](../modules/knowledge_generation.md) | — |
| `knowledge_projection` | import | [knowledge_projection](../modules/knowledge_projection.md) | — |
| `lint_service` | import | [lint_service](../modules/lint_service.md) | — |

> References: showing 12 of 47 logical references; 35 omitted by the 12-row generated summary limit.

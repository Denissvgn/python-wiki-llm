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
    n6["_comparison_entries (src/llm_wiki_cli/services/drift_comparison.py)"]
    n7["_comparison_header (src/llm_wiki_cli/services/drift_comparison.py)"]
    n8["_comparison_page (src/llm_wiki_cli/services/drift_comparison.py)"]
    n9["_comparison_retired (src/llm_wiki_cli/services/drift_comparison.py)"]
    n10["_comparison_row (src/llm_wiki_cli/services/drift_comparison.py)"]
    n11["_comparison_section (src/llm_wiki_cli/services/drift_comparison.py)"]
    n12["_dropped_descriptions (src/llm_wiki_cli/services/drift_comparison.py)"]
    n13["_row_delta (src/llm_wiki_cli/services/drift_comparison.py)"]
    n14["_set_own_sections_apart (src/llm_wiki_cli/services/drift_comparison.py)"]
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
    n14 --> n0
    click n0 "../modules/wiki_surface.md"
    click n3 "../modules/status_cmd.md"
    click n4 "../modules/bootstrap_runtime.md"
    click n5 "../modules/documentation_worklist.md"
    click n6 "../modules/drift_comparison.md"
    click n7 "../modules/drift_comparison.md"
    click n8 "../modules/drift_comparison.md"
    click n9 "../modules/drift_comparison.md"
    click n10 "../modules/drift_comparison.md"
    click n11 "../modules/drift_comparison.md"
    click n12 "../modules/drift_comparison.md"
    click n13 "../modules/drift_comparison.md"
    click n14 "../modules/drift_comparison.md"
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
| `_comparison_entries` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_header` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_page` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_retired` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_row` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_comparison_section` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_dropped_descriptions` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_row_delta` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |
| `_set_own_sections_apart` | type_reference | [drift_comparison](../modules/drift_comparison.md) | — |

> References: showing 12 of 69 logical references; 57 omitted by the 12-row generated summary limit.

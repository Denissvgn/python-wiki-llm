# _SurfaceInitializationPlan

**Location:** `src/llm_wiki_cli/services/sync_runtime.py:1865`
**Kind:** Class
**Bases:** —
**Module:** [sync_runtime](../modules/sync_runtime.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_SurfaceInitializationPlan` in `src/llm_wiki_cli/services/sync_runtime.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `surfaces` | `dict[str, dict]` | *required* | — |
| `policy_changed` | `bool` | *required* | — |
| `flow_entries` | `tuple[dict, ...]` | *required* | — |
| `new_flow_entries` | `tuple[dict, ...]` | *required* | — |
| `excluded_flow_tests` | `int` | *required* | — |
| `dependency_inventory` | `dict` | *required* | — |
| `dependency_analysis` | `dict \| None` | *required* | — |
| `dependency_target_pages` | `tuple[str, ...]` | *required* | — |
| `new_dependency_pages` | `tuple[str, ...]` | *required* | — |
| `requested_surfaces` | `frozenset[str]` | *required* | — |
| `excluded_dependency_tests` | `int` | `0` | — |
| `api_contracts` | `dict \| None` | `None` | — |
| `api_contract_target` | `bool` | `False` | — |
| `new_api_contract_page` | `bool` | `False` | — |
| `generation_inputs` | `dict[str, object]` | `field(default_factory=dict)` | — |
| `generation_inputs_changed` | `bool` | `False` | — |
| `managed_flow_page_paths` | `frozenset[str]` | `frozenset()` | — |
| `managed_workflow_page_paths` | `frozenset[str]` | `frozenset()` | — |
| `new_workflow_page_paths` | `tuple[str, ...]` | `()` | — |
| `workflow_moves` | `tuple[tuple[str, str], ...]` | `()` | — |
| `managed_surface_index` | `bool` | `False` | — |
| `prior_surface_source_overrides` | `tuple[tuple[str, str], ...]` | `()` | — |
| `prior_flow_entries` | `tuple[dict, ...]` | `()` | — |
| `protected_retirement_paths` | `tuple[str, ...]` | `()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `created_pages` | `() -> int` | `@property` | — |
| `has_work` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_SurfaceInitializationPlan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1["_append_log (src/llm_wiki_cli/services/sync_runtime.py)"]
    n2["_apply_surface_page_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_apply_sync_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_build_surface_initialization_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_build_sync_graph_observations (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["_canonical_sync_surface_flow_targets (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["_initialization_flow_entries (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["_large_surface_message (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_print_surface_summary (src/llm_wiki_cli/services/sync_runtime.py)"]
    n10["_regenerate_api_contracts_page (src/llm_wiki_cli/services/sync_runtime.py)"]
    n11["_retained_initialization_source_overrides (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/sync_runtime.md"
    click n1 "../modules/sync_runtime.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/sync_runtime.md"
    click n5 "../modules/sync_runtime.md"
    click n6 "../modules/sync_runtime.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/sync_runtime.md"
    click n9 "../modules/sync_runtime.md"
    click n10 "../modules/sync_runtime.md"
    click n11 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_runtime](../modules/sync_runtime.md) | 2 | `api_contract_target`, `api_contracts`, `dependency_analysis`, `dependency_inventory`, `dependency_target_pages`, `excluded_dependency_tests`, `excluded_flow_tests`, `flow_entries`, `generation_inputs`, `generation_inputs_changed`, `managed_flow_page_paths`, `managed_surface_index` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_append_log` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_surface_page_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_sync_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_build_surface_initialization_plan` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_build_surface_initialization_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_build_sync_graph_observations` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_canonical_sync_surface_flow_targets` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_initialization_flow_entries` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_large_surface_message` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_print_surface_summary` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_regenerate_api_contracts_page` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_retained_initialization_source_overrides` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.

# _SyncRunOptions

**Location:** `src/llm_wiki_cli/services/sync_runtime.py:1834`
**Kind:** Class
**Bases:** —
**Module:** [sync_runtime](../modules/sync_runtime.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Binds source/wiki roots, source-selection and generation policy, helper/cache
locations and write-review options for one sync invocation. Optional repair paths
are canonical POSIX keys relative to the original source root; they constrain
application without replacing the complete selection or inventory. Scoped repair
requires built-in producers and cannot request storage or surface-policy changes.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `src_dir` | `str` | *required* | — |
| `wiki_dir` | `Path` | *required* | — |
| `allow_external_src` | `bool` | *required* | — |
| `cache_options` | `InventoryCacheOptions` | *required* | — |
| `cache_stats_enabled` | `bool` | *required* | — |
| `parallel_jobs` | `int` | *required* | — |
| `job_request` | `ExtractionJobRequest` | *required* | — |
| `plan_reporter` | `Callable[[ExtractionJobPlan], None] \| None` | *required* | — |
| `helper_cache_dir` | `str \| None` | *required* | — |
| `include_tests` | `Iterable[str] \| None` | *required* | — |
| `force` | `bool` | *required* | — |
| `preserve_semantic` | `bool` | *required* | — |
| `initialize_surfaces` | `frozenset[str]` | *required* | — |
| `flow_categories` | `frozenset[str] \| None` | *required* | — |
| `exclude_tests` | `bool` | *required* | — |
| `dry_run` | `bool` | *required* | — |
| `include_plugins` | `bool` | *required* | — |
| `openapi_file` | `str \| None` | *required* | — |
| `clear_openapi_file` | `bool` | *required* | — |
| `source_selection` | `str \| Path \| None` | *required* | — |
| `writer_refused` | `bool` | `False` | — |
| `captured_revision` | `str \| None` | `None` | — |
| `rebuild_knowledge` | `bool` | `False` | — |
| `knowledge_format` | `str \| None` | `None` | — |
| `capture_cache_options` | `InventoryCacheOptions \| None` | `None` | — |
| `repair_paths` | `tuple[str, ...]` | `()` | — |
| `retire_missing_sources` | `tuple[str, ...]` | `()` | — |
| `retire_missing_pages` | `tuple[str, ...]` | `()` | — |
| `release_historical_pages` | `tuple[str, ...]` | `()` | — |
| `expected_historical_release` | `str \| None` | `None` | — |
| `log_date` | `str` | `field(default_factory=lambda: current_host().today().isoformat())` | — |
| `delivery` | `GitDelivery \| None` | `None` | — |
| `commits` | `WikiCommits \| None` | `None` | — |
| `layout` | `Layout \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_SyncRunOptions (src/llm_wiki_cli/services/sync_runtime.py)"]
    n1["_range_sync_options (src/llm_wiki_cli/services/sync_range.py)"]
    n2["_applied_sync_has_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["_apply_current_infrastructure_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n4["_apply_deselected_infrastructure_pages (src/llm_wiki_cli/services/sync_runtime.py)"]
    n5["_apply_infrastructure_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n6["_apply_prepared_sync (src/llm_wiki_cli/services/sync_runtime.py)"]
    n7["_apply_surface_page_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["_apply_sync_changes (src/llm_wiki_cli/services/sync_runtime.py)"]
    n9["_build_generated_section_context (src/llm_wiki_cli/services/sync_runtime.py)"]
    n10["_build_surface_initialization_plan (src/llm_wiki_cli/services/sync_runtime.py)"]
    n11["_build_sync_graph_observations (src/llm_wiki_cli/services/sync_runtime.py)"]
    n12["_canonical_sync_surface_flow_targets (src/llm_wiki_cli/services/sync_runtime.py)"]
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
    n12 --> n0
    click n0 "../modules/sync_runtime.md"
    click n1 "../modules/sync_range.md"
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
    click n12 "../modules/sync_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_runtime](../modules/sync_runtime.md) | 0 | `allow_external_src`, `cache_options`, `cache_stats_enabled`, `capture_cache_options`, `captured_revision`, `clear_openapi_file`, `commits`, `delivery`, `dry_run`, `exclude_tests`, `expected_historical_release`, `flow_categories` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_range_sync_options` | call | [sync_range](../modules/sync_range.md) | 1 |
| `_applied_sync_has_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_current_infrastructure_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_deselected_infrastructure_pages` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_infrastructure_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_prepared_sync` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_surface_page_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_apply_sync_changes` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_build_generated_section_context` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_build_surface_initialization_plan` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_build_sync_graph_observations` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `_canonical_sync_surface_flow_targets` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |

> References: showing 12 of 52 logical references; 40 omitted by the 12-row generated summary limit.

# drift_views Module

**Path:** `src/llm_wiki_cli/services/drift_views.py`

## Description

Discover source-derived global, flow and workflow targets on one endpoint.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `extraction_service` |
| `.change_selection` | `_safe_diff_path` |
| `.drift_dependents` | `EndpointDependents` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_lookups` | `LookupLimits` |
| `.drift_owners` | `OwnedSection` |
| `.drift_sections` | `RecordedOwnership` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `dataclass`, `replace` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_storage` | `MAX_OBJECT_BYTES`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.section_ownership` | `SectionOwnership`, `observe_page_sections` |
| `llm_wiki_engine.source_selection` | `locate_exact_repository_path` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path`, `mcp_uri` |
| `pathlib` | `Path` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_views.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_views.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (16) |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ViewPage](../entities/ViewPage.md) | 29 | — | — |
| [ViewDiscovery](../entities/ViewDiscovery.md) | 40 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_workflows` | `(inventory: dict)` | — | — |
| `paired_workflow_rosters` | `(snapshots: DriftSnapshots) -> tuple[dict[str, _WorkflowRoster], set[str]]` | — | Include both destinations when another owner changes a workflow's name. |
| `_candidates` | `(endpoint: DriftEndpoint, affected: EndpointDependents, full: bool, gaps: set[str], workflows: _WorkflowRoster \| None = None, moved: set[str] \| None = None) -> tuple[ViewPage, ...]` | — | — |
| `_existing` | `(wiki: Path, pages: tuple[ViewPage, ...]) -> set[str]` | — | Resolve each directory once, including exact spelling on insensitive hosts. |
| `_matches_entry` | `(page: ViewPage, markdown: str, recorded: RecordedOwnership \| None) -> bool` | — | A command or normalized workflow name can switch callables within one file. |
| `_observe` | `(endpoint: DriftEndpoint, wiki_dir: str, pages: tuple[ViewPage, ...], limits: LookupLimits, gaps: set[str], recorded: RecordedOwnership \| None) -> dict[str, tuple[OwnedSection, ...]]` | — | — |
| `discover_views` | `(endpoint: DriftEndpoint, affected: EndpointDependents, *, wiki_dir: str, scope: str, global_change: bool, recorded: RecordedOwnership \| None, limits: LookupLimits = LookupLimits(), workflows: _WorkflowRoster \| None = None, moved_workflows: set[str] \| None = None) -> ViewDiscovery` | — | Keep whole-page candidates even when no committed section is available. |

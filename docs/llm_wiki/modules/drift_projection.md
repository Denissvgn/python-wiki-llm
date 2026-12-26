# drift_projection Module

**Path:** `src/llm_wiki_cli/services/drift_projection.py`

## Description

Expected code-docs pages from the captured source inventory.

A staged sync may preserve prose or skip a page on the strength of a manifest.
Project the inputs to that simulation, before merging or skipping any pages.
The range checker supplies the same inputs from independent cold captures.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `bootstrap_runtime` |
| `.domain_pack` | `CODE_DOCS_PACK`, `using_pack` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_mapping` | `EndpointMapping` |
| `.drift_owners` | `OwnedPage`, `_generator_inventory`, `_sections` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSource` |
| `.knowledge_orchestration` | `runtime_generation_options` |
| `.source_snapshot` | `SourceSnapshot` |
| `.sync_analysis` | `compute_sync_diff` |
| `.sync_transitions` | `PageTransition`, `plan_page_transitions` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `llm_wiki_engine.io` | `read_md` |
| `llm_wiki_engine.knowledge_evidence` | `UNKNOWN_INSUFFICIENT_INVENTORY` |
| `llm_wiki_engine.markdown_sections` | `normalize_markdown` |
| `llm_wiki_engine.sync_manifest` | `SyncManifest` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path`, `collect_wiki_pages`, `mcp_uri` |
| `pathlib` | `Path` |
| `types` | `MappingProxyType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_projection.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_projection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (2) |
| Outbound | `src` (17) |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SourceProjection](../entities/SourceProjection.md) | 37 | — | — |
| [SyncProjection](../entities/SyncProjection.md) | 45 | — | Keep actual preview decisions separate from independent expectations. |
| [SyncBasis](../entities/SyncBasis.md) | 55 | — | Where a sync of one commit takes the text of its source pages from. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `sync_basis` | `(source: DriftSource, manifest: SyncManifest \| None, wiki: Path \| None, retained: frozenset[str]) -> SyncBasis` | — | Ask the plan of a sync, which reads the committed manifest and page names only. |
| `staged_source_pages` | `(wiki: Path) -> Mapping[str, str]` | — | Include skipped and retained source pages before the private copy disappears. |
| `accepted_source_depth` | `(manifest: SyncManifest \| None) -> str` | — | Only the committed base can establish a shallow generation profile. |
| `_shallow_python_inventory` | `(inventory: dict) -> dict \| None` | — | Recover the Python extractor's slim records without re-reading source. |
| `_source_projection` | `(scope: str, pages: dict[str, str], gaps: set[str], count: int \| None, docstrings: dict[str, str] \| None = None) -> SourceProjection` | — | — |
| `_render_sources` | `(inventory: dict, snapshot: SourceSnapshot, selected: set[str], expected: Mapping[str, OwnedPage] \| None, pages: dict[str, str], gaps: set[str], *, dependencies_enabled: bool, deep: bool, docstrings: dict[str, str]) -> None` | — | — |
| `project_inventory` | `(inventory: dict, snapshot: SourceSnapshot, *, scope: str, mapping: EndpointMapping \| None = None, dependencies_enabled: bool = True, depth: str = 'full') -> SourceProjection` | — | Render a prepared full inventory, optionally restricted to mapped pages. |
| `project_sources` | `(endpoint: DriftEndpoint, mapping: EndpointMapping, *, retained_paths: frozenset[str], scope: str, dependencies_enabled: bool = True, depth: str = 'full') -> SourceProjection` | — | Project only accepted sources, with retention supplied by the prior basis. |

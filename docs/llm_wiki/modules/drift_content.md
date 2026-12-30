# drift_content Module

**Path:** `src/llm_wiki_cli/services/drift_content.py`

## Description

Verify generated Markdown inside a pair of immutable drift snapshots.

The committed base supplies rendering policy. Neither its Markdown nor the
candidate's manifest is an oracle for the expected content of a live page.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `bootstrap_runtime` |
| `.change_selection` | `_safe_diff_path` |
| `.described_pages` | `recorded_rows`, `recorded_texts`, `repeated_rows` |
| `.drift_admission` | `named_paths` |
| `.drift_comparison` | `Docstrings`, `SectionDifference`, `compare_page`, `described_row`, `described_rows` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_lookups` | `LookupLimits` |
| `.drift_mapping` | `EndpointMapping`, `SectionImpact`, `map_affected_sections` |
| `.drift_owners` | `OwnedPage`, `_generator_inventory` |
| `.drift_projection` | `SyncBasis`, `accepted_source_depth`, `project_sources`, `sync_basis` |
| `.drift_python` | `PythonExport` |
| `.drift_reachability` | `GraphLimits` |
| `.drift_sections` | `_wiki_root` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots`, `DriftSource` |
| `.drift_traversal` | `FlowVerification` |
| `.drift_view_projection` | `ViewProjection`, `project_views` |
| `.drift_views` | `ViewPage` |
| `.knowledge_orchestration` | `runtime_generation_options` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Iterable`, `Mapping`, `Set` |
| `dataclasses` | `dataclass`, `replace` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `compact_text` |
| `llm_wiki_engine.historical_sources` | `STALE_HEADER` |
| `llm_wiki_engine.io` | `decode_markdown_bytes` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json` |
| `llm_wiki_engine.knowledge_storage` | `MAX_OBJECT_BYTES`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.markdown_sections` | `WrittenTexts` |
| `llm_wiki_engine.source_retirement` | `SOURCE_MEMBER_REMOVED_HEADER`, `historical_entity_semantics` |
| `llm_wiki_engine.source_selection` | `locate_exact_repository_path` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME`, `ManifestPageSource`, `PRODUCER_BASIS_INCOMPATIBLE`, `SyncManifest`, `TOMBSTONE_SOURCE_MISSING` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path`, `collect_wiki_pages`, `mcp_uri` |
| `pathlib` | `Path` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_content.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_content.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (32) |

> All 35 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ContentMismatch](../entities/ContentMismatch.md) | 59 | — | An owned obligation. Human prose is absent from both comparison hashes. |
| [ContentVerification](../entities/ContentVerification.md) | 72 | — | Carry identical mismatches or proven subsets for the same owner. |
| [_Wiki](../entities/Wiki.md) | 121 | — | — |
| [_Expected](../entities/Expected.md) | 202 | — | — |
| [_Inspection](../entities/Inspection.md) | 362 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `manifest_present` | `(endpoint: DriftEndpoint, wiki: str) -> bool` | — | Distinguish a missing initial baseline from an unreadable existing one. |
| `language_coverage` | `(endpoint: DriftEndpoint) -> RuleFacts` | — | Keep files in unsupported languages visible. No generated page claims their contents. |
| `file_coverage` | `(endpoint: DriftEndpoint) -> RuleFacts` | — | Keep files and submodules visible that a sync of the same commit leaves out. |
| `_committed_wiki` | `(endpoint: DriftEndpoint, wiki_dir: str) -> _Wiki` | — | — |
| `_with_ownership` | `(wiki: _Wiki, mapping: EndpointMapping) -> _Wiki` | — | — |
| `_enabled_views` | `(prior: _Wiki) -> tuple[frozenset[PageKind], bool, str]` | — | — |
| `_expected_content` | `(endpoint: DriftEndpoint, mapping: EndpointMapping, scope: str, retained: frozenset[str], *, prior: DriftEndpoint, wiki_dir: str, wiki: _Wiki, limits: LookupLimits) -> _Expected` | — | — |
| `_former_owner` | `(path: str, wiki: _Wiki) -> ManifestPageSource \| None` | — | Return the declaration that is gone, if the last sync has kept this page for it. |
| `_retired_content` | `(path: str, text: str, wiki: _Wiki, current: Set[ManifestPageSource]) -> bool` | — | A marker alone cannot retire a live page or prove the old identity. |
| `_recorded_page` | `(path: str, recorded: ManifestPageSource) -> OwnedPage` | — | — |
| `_recorded_texts` | `(manifests: Iterable[SyncManifest \| None], owner: OwnedPage \| ViewPage) -> tuple[set[tuple[str, str]], tuple[str, ...], Mapping \| None]` | — | Return what earlier syncs wrote on one source page: its table rows and docstrings. |
| `_written_texts` | `(manifests: Iterable[SyncManifest \| None], owner: OwnedPage \| ViewPage) -> WrittenTexts \| None` | — | Return what the last sync has written into each row of a source page, for its next one. |
| `_difference` | `(owner: OwnedPage \| ViewPage, difference: SectionDifference) -> ContentMismatch` | — | — |
| `_row_mismatches` | `(item: ContentMismatch) -> tuple[ContentMismatch, ...]` | — | Keep row identities qualified by the same page, owner and locator. |
| `_partial_repair` | `(item: ContentMismatch, prior: ContentMismatch \| None) -> bool` | — | The owner and expected content must be unchanged for a live section. |
| `_inspect_content` | `(scope: str, wiki: _Wiki, expected: _Expected, *, limits: LookupLimits, prior: _Wiki, retired: Mapping[str, OwnedPage \| ViewPage], unowned: Set[str], basis: SyncBasis, unbound: Set[str] = frozenset(), previous: _Expected \| None = None, previous_actual: Mapping[str, str] \| None = None, split: frozenset[str] = frozenset()) -> _Inspection` | — | Bound the read and its mandatory recheck together, separately per endpoint. |
| `_reaches_wiki` | `(snapshots: DriftSnapshots, wiki_dir: str) -> bool` | — | Whether any page can depend on something that this change contains. |
| `_endpoint_of` | `(source: str) -> tuple[str \| None, str]` | — | Split a collector's source into its endpoint and the subject at that endpoint. |
| `_attribute_gaps` | `(snapshots: DriftSnapshots, wiki_dir: str, reaches: bool, rules: tuple[RuleFacts, ...], after: _Expected, candidate: _Inspection, settled: Set[str], unchanged: Set[str], edited: Set[str]) -> tuple[tuple[RuleFacts, ...], RuleFacts \| None]` | — | Separate the gaps that this change causes from older ones. |
| `verify_generated_content` | `(snapshots: DriftSnapshots, *, wiki_dir: str = DEFAULT_LAYOUT.wiki_dir, public_api: Iterable[PythonExport] = (), boundaries: Mapping[str, str] \| None = None, manifests: Iterable[str] = (), lockfiles: Iterable[str] = (), page_size: int = 100, lookup_limits: LookupLimits = LookupLimits(), graph_limits: GraphLimits = GraphLimits(), full_scope: bool = False) -> ContentVerification` | — | Compare actual bytes on both sides, using the accepted base rendering policy. |

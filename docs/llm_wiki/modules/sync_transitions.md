# sync_transitions Module

**Path:** `src/llm_wiki_cli/services/sync_transitions.py`

## Description

Read-only ownership and filesystem preflight for entity/module page writes.

Retained page repair plans can carry source-derived section corrections as well
as link corrections, with exact expected bytes and an explicit reason. Both
retain the existing ownership, mutation and durable-original recovery boundary.

Validated retired coordinates participate in exact-owner revival. Their occupied
paths cannot be claimed by another live owner. Retirement history repairs use
the same expected-byte guards and durable preimage journal as other retained
page repairs; interrupted application retains recovery data and refuses blind
retry.

## Imports

| Source | Symbols |
|--------|---------|
| `.bootstrap_runtime` | `_module_name_from_path` |
| `.governed_names` | `governed_names` |
| `.page_custody` | `MergedPages`, `PageCustody`, `RetainedPage`, `trace_page_custody` |
| `.sync_analysis` | `_recorded_entity_pages` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `collections.abc` | `Set` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine` | `historical_sources` |
| `llm_wiki_engine.knowledge_evidence` | `sha256_bytes` |
| `llm_wiki_engine.knowledge_governance` | `GOVERNANCE_FILENAME`, `load_governance` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES`, `KnowledgeStorageError`, `MAX_EXPANDED_BYTES` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession`, `StorageReadSession` |
| `llm_wiki_engine.markdown_sections` | `normalize_markdown` |
| `llm_wiki_engine.source_retirement` | `retired_entity_mappings` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest`, `PRODUCER_BASIS_INCOMPATIBLE` |
| `llm_wiki_engine.sync_ownership` | `PageTransitionError`, `SyncOwnershipError` |
| `llm_wiki_engine.sync_retained_links` | `repair_retained_page_links` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `WikiSurfaceError`, `canonical_path` |
| `pathlib` | `Path` |
| `stat` | `stat` |
| `typing` | `Mapping` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/sync_transitions.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/sync_transitions.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (12) |
| Outbound | `src` (16) |

> All 26 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PageTransition](../entities/PageTransition.md) | 30 | — | — |
| [StagedPageMove](../entities/StagedPageMove.md) | 55 | — | — |
| [RetainedPageRepair](../entities/RetainedPageRepair.md) | 63 | — | — |
| [ReleasedPageInputs](../entities/ReleasedPageInputs.md) | 77 | — | Evidence from this run's source capture and its validated previous native projection. |
| [PageTransitionPlan](../entities/PageTransitionPlan.md) | 84 | — | — |
| [_Ownership](../entities/Ownership.md) | 186 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_retained_page_repairs` | `(wiki_dir: Path, transitions: list[PageTransition], prior: _Ownership, existing: Mapping[str, tuple[str, bool]], deleted_source_paths: frozenset[str], retained: tuple[RetainedPage, ...], merged: MergedPages \| None) -> tuple[RetainedPageRepair, ...]` | — | — |
| `_page_path` | `(scope: str, page: str) -> str` | — | — |
| `_prior_ownership` | `(manifest: SyncManifest) -> _Ownership` | — | — |
| `_existing_pages` | `(wiki_dir: Path) -> dict[str, tuple[str, bool]]` | — | Inventory names and file kinds without reading content or following links. |
| `_current_pages` | `(inventory: Mapping[str, Mapping], module_pages: Mapping[str, str], entity_pages: Mapping[tuple[str, str, int], str]) -> dict[ManifestPageSource, str]` | — | — |
| `_released_revivals` | `(wiki_dir, manifest, current, existing, enrolled, inputs)` | — | — |
| `_trace_custody` | `(manifest: SyncManifest, inventory: Mapping[str, Mapping], prior: _Ownership, existing: Mapping[str, tuple[str, bool]], current: Mapping[ManifestPageSource, str], source_content_hashes: Mapping[str, str] \| None, governed: Set[str] = frozenset()) -> PageCustody` | — | — |
| `_governed_names` | `(wiki_dir: Path) -> Set[str]` | — | Return all names that the governance ledger of a wiki keeps, if it has one. |
| `_inspected_pages` | `(wiki_dir: Path) -> dict[str, tuple[str, bool]]` | — | — |
| `_located_pages` | `(wiki_dir: Path, manifest: SyncManifest) -> dict[str, tuple[str, bool]]` | — | Return the files of the wiki by the recorded names of their pages. |
| `source_page_custody` | `(wiki_dir: Path, manifest: SyncManifest, inventory: Mapping[str, Mapping], *, module_page_map: Mapping[str, str], entity_occurrence_page_map: Mapping[tuple[str, str, int], str], source_content_hashes: Mapping[str, str] \| None = None) -> PageCustody` | — | Return which recorded pages continue, and the place of all others. |
| `continued_owners` | `(manifest: SyncManifest, inventory: Mapping[str, Mapping], *, module_page_map: Mapping[str, str], entity_occurrence_page_map: Mapping[tuple[str, str, int], str], source_content_hashes: Mapping[str, str]) -> Mapping[ManifestPageSource, ManifestPageSource]` | — | Return the recorded declaration that each current one continues, without a look at the wiki. |
| `current_page_keys` | `(inventory: Mapping[str, Mapping], *, module_page_map: Mapping[str, str], entity_occurrence_page_map: Mapping[tuple[str, str, int], str]) -> Set[str]` | — | Return the keys of all names that the current classes and modules need. |
| `plan_page_transitions` | `(wiki_dir: Path, manifest: SyncManifest, inventory: Mapping[str, Mapping], *, module_page_map: Mapping[str, str], entity_occurrence_page_map: Mapping[tuple[str, str, int], str], refresh_sources: frozenset[str] = frozenset(), deleted_source_paths: frozenset[str] = frozenset(), released_inputs: ReleasedPageInputs \| None = None, source_content_hashes: Mapping[str, str] \| None = None) -> PageTransitionPlan` | — | Plan every live source-owned page using supplied names, without mutations. |
| `find_missing_source_pages` | `(wiki_dir: Path, manifest: SyncManifest, inventory: Mapping[str, Mapping], *, module_page_map: Mapping[str, str], entity_occurrence_page_map: Mapping[tuple[str, str, int], str], refresh_sources: frozenset[str] = frozenset(), released_inputs: ReleasedPageInputs \| None = None, source_content_hashes: Mapping[str, str] \| None = None) -> dict[str, ManifestPageSource]` | — | Find missing canonical paths without inventing source changes or ownership. |

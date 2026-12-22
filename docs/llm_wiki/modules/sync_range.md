# sync_range Module

**Path:** `src/llm_wiki_cli/services/sync_range.py`

## Description

Read-only planning from a verified landing through the current Git tip.

The trusted caller identifies the last accepted landing. A requested range is
an attribution hint, never a way to narrow the sync inventory or guards.
Plans describe a disposable ordinary preview and confer no write authority.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `change_selection`, `knowledge_reuse`, `sync_analysis_cache`, `sync_runtime` |
| `.drift_content` | `ContentMismatch`, `verify_generated_content` |
| `.drift_owners` | `_generator_inventory` |
| `.drift_snapshots` | `DriftSnapshotError`, `DriftSnapshots`, `DriftSource`, `_PrivateHost`, `open_drift_snapshots` |
| `.extraction_jobs` | `extraction_job_request_for` |
| `.helper_runtime` | `PreparedHelperHandle` |
| `.inventory_cache` | `InventoryCacheOptions` |
| `.knowledge_orchestration` | `capture_committed_knowledge`, `runtime_source_snapshot_hash` |
| `.sync_guards` | `GuardCategory`, `SyncGuard`, `SyncGuardPlan` |
| `.sync_transitions` | `PageTransition` |
| `.team` | `TEAM_CONFIG_PATH`, `accepted_ownership` |
| `__future__` | `annotations` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass`, `replace` |
| `llm_wiki_engine.analysis_compatibility` | `producer_contracts` |
| `llm_wiki_engine.host` | `current_host`, `discarding_output`, `using_host` |
| `llm_wiki_engine.io` | `read_md` |
| `llm_wiki_engine.knowledge_artifacts` | `KnowledgeCommitResult` |
| `llm_wiki_engine.knowledge_evidence` | `hash_file`, `hash_json` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.progress` | `with_progress` |
| `llm_wiki_engine.section_ownership` | `SectionObservation`, `observe_page_sections` |
| `llm_wiki_engine.source_selection` | `SourceSelectionError` |
| `llm_wiki_engine.sync_manifest` | `SyncManifest` |
| `llm_wiki_engine.wiki_surface` | `collect_wiki_pages` |
| `pathlib` | `Path` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/sync_range.py"]
    n1 --> n0
    click n1 "../modules/sync_range.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `src` (25) |

> All 25 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PageChange](../entities/PageChange.md) | 41 | — | Whole-page hashes and both sides of each changed section, including removals. |
| [StorageInput](../entities/StorageInput.md) | 51 | — | — |
| [SyncRangePlan](../entities/SyncRangePlan.md) | 58 | — | Discovery obligations and actual preview changes stay independent. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_pages` | `(original: Path, staged: Path) -> tuple[PageChange, ...]` | — | Diff the actual full preview. Graph discovery can add work, never subtract it. |
| `_storage` | `(result: KnowledgeCommitResult) -> tuple[StorageInput, ...]` | — | — |
| `_inventory` | `(source: DriftSource, prior: SyncManifest)` | — | — |
| `_branch` | `(repository: Path, head_sha: str) -> str \| None` | — | Bind the full symbolic reference to the same commit, without Git's short-name guessing. |
| `_verified_landing_basis` | `(pair: DriftSnapshots, root: Path) -> tuple[SyncManifest, list[str]]` | — | — |
| `_range_sync_options` | `(source: DriftSource, root: Path, selection: str \| None, revision: str, writer_refused: bool) -> sync._SyncRunOptions` | — | — |
| `_plan_captured_range` | `(pair: DriftSnapshots, plan: SyncRangePlan, wiki: str, selection: str \| None, full_scope: bool) -> SyncRangePlan` | — | — |
| `plan_sync_range` | `(repository: Path, diff: str, *, landed_sha: str, source_root: str = '.', wiki_dir: str = DEFAULT_LAYOUT.wiki_dir, source_selection: str \| None = None, include_tests: tuple[str, ...] = (), trusted_helpers: tuple[PreparedHelperHandle, ...] = (), full_scope: bool = False) -> SyncRangePlan` | — | Plan from a trusted accepted Git commit, never from a caller-selected subset. |

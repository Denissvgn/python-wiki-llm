# sync_runtime Module

**Path:** `src/llm_wiki_cli/services/sync_runtime.py`

## Description

Plans incremental source and retained-page updates and commits a coherent wiki snapshot.

Workflow:
    1. Classify the wiki lifecycle, loading a managed manifest, safely seeding a
       legacy wiki with ``index.md``, or routing pristine/partial targets to
       bootstrap/migration before source extraction.
    2. Hash every source file in the current AST inventory.
    3. Compute a diff: new / changed / unchanged / removed files, moved classes.
    4. Apply changes surgically: regenerate pages for new/changed files, add a
       deprecation warning to removed-source pages, and qualify removed members in surviving modules.
    5. Rebuild index.md and append a log entry if anything changed.
    6. Save the updated manifest.


Eligible ordinary runs can reuse authenticated inventory, page maps and source
graph observations. API and entrypoint detectors still evaluate each invocation,
and changed observations invalidate the graph shortcut. The planning boundary
checks live wiki commitments before returning cached analysis; source identity
and ownership guards remain active. Missing-page recovery and final artifact
publication use their ordinary owning paths, including explicit full rebuild.
Capture diagnostics distinguish an unchanged knowledge fast path from a payload
that is qualified, over budget, or suppressed to preserve an unchanged snapshot.
Readiness precedes publication; only a successful owning commit permits cache
saving, and a capture skip never substitutes for required artifact writes.
Versioned inventory-only captures reuse extraction and page maps while restoring
all extraction sidecars for ordinary graph and typed-projection rebuilding. API
and entrypoint observations still evaluate live; only matching full graph
coverage requests the typed-graph shortcut.

Ordinary sync preflights retained source-derived sections against the active
renderer even when source hashes match. Repairs are apply-only output work and
use verified retained-page transitions; semantic ambiguity stops before writes.
A committed wiki projection cannot establish generated correctness by itself.

The ordinary plan also discovers source-member retirements before its unchanged
shortcut, including prior unqualified tombstones. Guarded retained-page repairs
prefix a history qualification while preserving content and durable originals.
The generated index distinguishes retired source members from live declarations.
Live moves consume their previous page ownership; exact reappearance clears the
retirement marker and regenerates current structure. Selection pruning removes
retirement records with deselected ownership.

A previously owned source that remains captured but produces no inventory entry
receives a narrow parser qualification. Valid emptiness retains the actual
module record and source commitment; failed or unavailable classification stops
before writes. Inventory absence alone never establishes a missing file.

Applied syncs retain a bounded operation journal for newly created Markdown
pages. Publication rejection leaves the old authority intact and emits an exact
recovery hash; it does not silently roll back pages or let later ownership checks
accept an unowned target. Explicit new-page recovery must precede an otherwise
blocked retry. Dry-run does not create a recovery journal.

Broad-update diagnosis keeps the raw source delta separate from generator
refresh expansion. Counts identify affected inputs, not source rewrites;
overlapping reasons are distinct from the deduplicated safety count. Refusal
shows a bounded path sample and captured/current generator versions when known.
Its literal preview command preserves roots, selection, helper/cache bindings
and planning options without granting force approval. Unprintable or oversized
command text uses repeat-original guidance instead. Dry-run uses that same
prepared plan and lists complete affected input paths, selection pruning,
page repairs and artifact actions. The sample bounds output, not analysis work.

Only a completed staged broad preview offers the reviewed apply route. The
caller can explicitly repeat the same invocation with force in place of dry-run;
the preview neither stores an approval nor applies force. Changed source,
helper, selection, provider or wiki inputs need another preview and review.
Owning sync replans current inputs, retains broad-change and ownership checks,
and refreshes evidence and provenance together. Guarded page writes compare
merged output with current text and skip matching results. Actual generated
changes remain visible even when source bytes match. Explicit recovery remains
separate from retrying a refused publication.

An unchanged source with captured invalid module/entity evidence is scheduled
for an owning evidence refresh only when current deep normalization accepts that
coordinate. The application diff names this input as evidence-refresh-additional;
the raw source diff remains unchanged. Pending refresh disables unchanged
knowledge reuse, retains normal broad-change guards and global reconciliation,
and commits fresh baselines even when the generator version label is unchanged.
Malformed or unsupported observations are not promoted as repaired.

With `--no-plugins --repair-evidence`, the command can limit an unchanged-source
evidence repair to canonical POSIX source keys while retaining full analysis and
reconciliation. It requires adopted valid authority and complete current producer
inputs. A producer transition must reproduce retained known observations and
preserve unselected structural evidence, pages and graph facts. Identical executable
observations can re-anchor to the actual captured issuer, reopening ordinary review
without losing history or acknowledging it. Isolated preflight and publication
checks reject wider logical changes or mixed edits; force cannot override them.

Isolated sync previews omit the two reserved root governance/storage runtime
lock files while keeping the live owner's coordination intact. Nested files
with those names and other authored data remain in the clone. An apply
preflight retains its owning locks; unsafe links and ordinary copy errors
still stop the operation.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `historical_retirement`, `module_retirement`, `knowledge_reuse`, `sync_analysis_cache` |
| `..` | `__version__` |
| `..config` | `PathValidationError`, `validate_path`, `validate_source_root`, `EXTRACTOR_REGISTRY` |
| `.api_contracts` | `ApiContractError`, `attach_routes_to_entry_points`, `build_api_contracts`, `link_entry_point_flows`, `load_openapi_document` |
| `.bootstrap_runtime` | `_build_entity_relationship_summary_map`, `_build_relationships`, `_generate_api_contracts_md`, `_generate_dependencies_md`, `_generate_entity_md`, `_generate_flow_md`, `_generate_index_md`, `_generate_load_order_md`, `_generate_module_md`, `_generate_workflow_md`, `_generate_infrastructure_md`, `_generated_diagram_style`, `_module_name_from_path`, `_page_name_for_module`, `_source_snapshot_log_lines`, `build_entity_occurrence_page_map`, `build_entity_page_map`, `build_module_page_map`, `shown_docstring`, `shown_semantics` |
| `.data_flow` | `analyze_data_flow`, `analyze_data_flow_detailed`, `build_data_flow_context` |
| `.dependencies` | `analyze_dependencies`, `build_dependency_observations`, `build_external_dependency_observations` |
| `.described_pages` | `rows_of_former_page`, `generated_page` |
| `.drift_check` | `run_check_cli` |
| `.drift_projection` | `SyncProjection`, `SyncProjection`, `project_inventory`, `staged_source_pages` |
| `.entrypoints` | `build_flow`, `build_flow_context`, `build_flow_detailed`, `entry_points_from_detailed_observations`, `get_detailed_entry_points`, `read_console_scripts` |
| `.extraction_jobs` | `ExtractionJobPlan`, `ExtractionJobRequest`, `extraction_job_request_for`, `print_extraction_job_plan` |
| `.extraction_service` | `InventoryResult`, `get_call_graph`, `get_inventory_result`, `get_docker_inventory`, `print_inventory_failures`, `resolve_call_observations`, `resolve_call_edges`, `InventoryRequest`, `prepare_inventory_helpers` |
| `.governed_names` | `identity_moves` |
| `.historical_release` | `run_release` |
| `.infrastructure_inventory` | `get_yaml_infrastructure_inventory`, `infrastructure_display_label` |
| `.infrastructure_sync` | `InfrastructureSyncError`, `InfrastructureSyncPlan`, `infrastructure_tombstone_markdown`, `build_infrastructure_sync_plan`, `with_infrastructure_deselection_generation_input`, `with_infrastructure_generation_input` |
| `.inventory_cache` | `InventoryCacheOptions`, `cache_options_for`, `cache_options_from_args`, `prepare_cache_options`, `InventoryCacheStats`, `format_cache_stats` |
| `.knowledge_orchestration` | `RUNTIME_GENERATION_OPTION_DEFAULTS`, `RuntimeKnowledgeInputs`, `CommittedKnowledgeState`, `capture_committed_knowledge`, `collect_runtime_repository_evidence`, `retain_recorded_repository_identity`, `committed_governance_bundle_id`, `committed_runtime_provenance`, `finalize_runtime_knowledge`, `runtime_generation_options`, `runtime_graph_analyzer_limitations`, `runtime_generation_options_hash`, `runtime_source_snapshot_hash` |
| `.lint_service` | `build_report`, `render_text` |
| `.merge_conflicts` | `known_texts` |
| `.merged_pages` | `Layout` |
| `.merged_surfaces` | `name_lost_texts` |
| `.module_maps` | `build_module_dependency_maps` |
| `.page_custody` | `MergedPages` |
| `.plugins` | `runtime_plugin_fallback_root`, `runtime_project_plugins_enabled` |
| `.scoped_sync_repair` | `ScopedRepairBoundary`, `ScopedRepairError`, `prepare_boundary`, `repair_paths` |
| `.source_snapshot` | `SourceSnapshot`, `build_source_snapshot`, `source_snapshot_matches_current_files`, `format_unsupported_source_summary`, `unsupported_source_summary` |
| `.sync_analysis` | `SyncDiff`, `SyncOwnershipError`, `compute_sync_diff` |
| `.sync_generated_sections` | `plan_generated_source_repairs`, `repair_source_sections` |
| `.sync_guards` | `SyncGuard`, `SyncGuardPlan`, `size_guards` |
| `.sync_service` | `SYNC_PAGE_COUNTERS`, `SyncError`, `SyncOutcome`, `SyncRequest`, `SyncRequestError`, `SyncStatus`, `uses_sync_check_options` |
| `.sync_transitions` | `PageTransition`, `PageTransitionPlan`, `ReleasedPageInputs`, `find_missing_source_pages`, `plan_page_transitions`, `source_page_custody`, `RetainedPageRepair`, `continued_owners`, `current_page_keys` |
| `.unrecorded_pages` | `with_unrecorded_pages` |
| `.wiki_commits` | `WikiCommits`, `WikiCommits`, `drop_unneeded_objects`, `last_state_files`, `lost_state_files` |
| `.wiki_git_delivery` | `GitDelivery`, `check_proposed_delivery`, `ownership_write_refusal` |
| `.wiki_lifecycle` | `WikiLifecycleState`, `bootstrap_guidance`, `classify_wiki_lifecycle`, `migration_guidance` |
| `.wiki_merge` | `listed`, `open_source_conflicts`, `lay_out`, `listed` |
| `.workflow_migration` | `WorkflowDestination`, `continues_workflow`, `has_generated_surface_shape`, `has_neutral_generated_behavior`, `recorded_workflow`, `rendered_workflow_targets`, `rewrite_workflow_links` |
| `__future__` | `annotations` |
| `collections` | `Counter` |
| `contextlib` | `contextmanager`, `nullcontext`, `suppress` |
| `contextvars` | `ContextVar` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass`, `field`, `replace`, `asdict` |
| `functools` | `partial` |
| `json` | `json` |
| `llm_wiki_engine` | `historical_sources` |
| `llm_wiki_engine.contracts` | `INITIALIZABLE_SURFACES` |
| `llm_wiki_engine.host` | `current_host`, `deferred_stdout`, `discarding_stdout`, `emit`, `recording_errors` |
| `llm_wiki_engine.io` | `MarkdownEncodingError`, `read_md`, `write_md` |
| `llm_wiki_engine.knowledge_artifacts` | `ArtifactWriteState`, `KnowledgeCommitResult`, `KnowledgeArtifactError`, `KnowledgeArtifactError` |
| `llm_wiki_engine.knowledge_envelope` | `RepositoryEvidence`, `build_repository_record` |
| `llm_wiki_engine.knowledge_evidence` | `hash_file`, `entity_observation_hash`, `is_valid_sha256`, `module_observation_hash`, `semantic_hash_for_file`, `sha256_bytes`, `UNKNOWN_INVALID_INVENTORY` |
| `llm_wiki_engine.knowledge_governance` | `GOVERNANCE_FILENAME`, `GOVERNANCE_LOCK_FILENAME`, `GovernanceError`, `GovernanceLedger`, `load_governance`, `ConceptGovernanceReference`, `natural_key_for`, `reconcile_concepts` |
| `llm_wiki_engine.knowledge_links` | `iter_resolved_page_links` |
| `llm_wiki_engine.knowledge_model` | `WorkingTreeState`, `PAGE_KIND_TO_CONCEPT_KIND` |
| `llm_wiki_engine.knowledge_storage` | `MAX_EXPANDED_BYTES`, `KnowledgeStorageError`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession`, `_absolute_path`, `StorageReadSession`, `_absolute_path` |
| `llm_wiki_engine.knowledge_storage_lifecycle` | `_committed_inputs`, `_outside_tree`, `finalize_knowledge_storage` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.maintenance_evidence` | `current_acknowledgments` |
| `llm_wiki_engine.maintenance_protocol` | `STORAGE_LOCK_FILENAME`, `unlink_maintenance_page`, `guard_maintenance_owner`, `WikiWriteBasis`, `captured_wiki_files`, `MaintenanceProtocolError`, `maintenance_write_operation`, `MaintenanceProtocolError` |
| `llm_wiki_engine.markdown_sections` | `WrittenTexts`, `format_table_row`, `is_placeholder_description`, `is_table_separator`, `normalize_markdown`, `preserve_index_custom_sections`, `preserve_level_two_section_exact`, `preserve_table_description_cells`, `replace_section_body`, `section_body`, `section_bounds`, `semantic_table_key`, `should_preserve_semantic_value`, `split_table_row`, `table_description_cells`, `trim_blank_lines`, `description_parts`, `is_generated_section`, `parse_markdown_document`, `parse_markdown_document` |
| `llm_wiki_engine.paths` | `display_project_path`, `render_shell_command`, `is_test_source_path`, `portable_source_root_label` |
| `llm_wiki_engine.progress` | `observed_phase`, `record_counts` |
| `llm_wiki_engine.section_ownership` | `SemanticMergeResult`, `merge_entity_semantics`, `merge_module_semantics`, `merge_semantic_markdown`, `replace_generated_section` |
| `llm_wiki_engine.source_retirement` | `SOURCE_MEMBER_REMOVED_HEADER`, `SourceRetirementError`, `discover_retired_entities`, `read_entity_retirement_state`, `historical_entity_semantics`, `retired_entity_semantics`, `with_entity_retirement_state` |
| `llm_wiki_engine.source_selection` | `SourceSelectionError`, `SourceSelectionPolicy`, `path_is_selected`, `resolve_source_selection`, `validate_persisted_source_selection_identity` |
| `llm_wiki_engine.sync_manifest` | `EVIDENCE_NOT_RECORDED`, `LEGACY_EVIDENCE_UNAVAILABLE`, `MANIFEST_FILENAME`, `MANIFEST_REPAIR_UNAVAILABLE`, `MANIFEST_STATE_UNAVAILABLE`, `MANIFEST_VERSION`, `ManifestPageSource`, `SourceSelectionPruneResult`, `SyncManifest`, `generated_semantics_for_file`, `prune_manifest_for_source_selection`, `retained_concept_page_paths`, `unrecognised_generation_input_records` |
| `llm_wiki_engine.sync_recovery` | `check_sync_capacity`, `check_staging_space`, `preflight_sync_pages`, `capture_new_sync_pages`, `SyncRecoveryError`, `SyncRecoveryError` |
| `llm_wiki_engine.sync_transition_execution` | `PageTransitionExecution`, `assert_no_pending_page_moves`, `preview_maintenance_preimages` |
| `llm_wiki_engine.validation` | `portable_path_key`, `resolve_portable_workspace_path` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `WikiSurfaceError`, `canonical_path`, `collect_wiki_pages`, `mcp_uri` |
| `llm_wiki_engine.wiki_surface_index` | `SURFACE_INDEX_FILENAME`, `WIKI_SURFACE_INDEX_SCHEMA_VERSION`, `evaluate_surface_index` |
| `llm_wiki_engine.wiki_write_basis` | `ACTIVE_WRITE_BASIS`, `ACTIVE_WRITE_BASIS`, `ACTIVE_WRITE_BASIS`, `ACTIVE_WRITE_BASIS` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `shutil` | `shutil` |
| `tempfile` | `tempfile` |
| `typing` | `TYPE_CHECKING`, `Callable`, `Iterable`, `Mapping`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/sync_runtime.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/sync_runtime.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (5) |
| Outbound | `src` (71) |

> All 76 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SyncAborted](../entities/SyncAborted.md) | 305 | `SystemExit` | Sync stopped after writing why to the host's stderr. |
| [SyncRequestAborted](../entities/SyncRequestAborted.md) | 315 | `SyncAborted` | The request's options were rejected before any sync work started. |
| [_GuardRefusal](../entities/GuardRefusal.md) | 319 | `SyncAborted` | The write was refused for reasons already present in the plan. |
| [_OutcomeRecorder](../entities/OutcomeRecorder.md) | 324 | — | — |
| [GeneratedSurfacePruneError](../entities/GeneratedSurfacePruneError.md) | 368 | `ValueError` | A stale generated page cannot be removed without explicit authority. |
| [SyncRuntimeRefreshError](../entities/SyncRuntimeRefreshError.md) | 372 | `ValueError` | A runtime-basis transition cannot be applied in the requested mode. |
| [SyncResult](../entities/sync_runtime_SyncResult.md) | 725 | — | — |
| [_ApplyDiffContext](../entities/ApplyDiffContext.md) | 766 | — | — |
| [_GeneratedSectionContext](../entities/GeneratedSectionContext.md) | 788 | — | — |
| [_SyncRunOptions](../entities/SyncRunOptions.md) | 1859 | — | — |
| [_SyncPageMaps](../entities/SyncPageMaps.md) | 1897 | — | — |
| [_ExtractedSyncInventory](../entities/ExtractedSyncInventory.md) | 1904 | — | — |
| [_SyncEntryPointAnalysis](../entities/SyncEntryPointAnalysis.md) | 1910 | — | — |
| [_RuntimeGraphObservations](../entities/RuntimeGraphObservations.md) | 1916 | — | — |
| [_SurfaceInitializationPlan](../entities/SurfaceInitializationPlan.md) | 1932 | — | — |
| [_GuardInputs](../entities/GuardInputs.md) | 1977 | — | The same observations apply when a normal sync can reuse its prior output. |
| [_PreparedSyncRun](../entities/PreparedSyncRun.md) | 1998 | `_GuardInputs` | — |
| [_ReusedSync](../entities/ReusedSync.md) | 2021 | — | — |
| [_GeneratedSurfaceTransition](../entities/GeneratedSurfaceTransition.md) | 2028 | — | Prior ownership proof and generated pages that cross the live boundary. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_record_outcome` | `(status: SyncStatus, result: object = None) -> None` | — | — |
| `_cache_options_from_args` | `(args) -> InventoryCacheOptions` | — | — |
| `_print_cache_stats` | `(stats: InventoryCacheStats \| None, *, enabled: bool) -> None` | — | — |
| `_is_valid_manifest_hash` | `(value: object) -> bool` | — | — |
| `_invalid_manifest_hash_paths` | `(manifest: 'SyncManifest') -> list[str]` | — | — |
| `_build_manifest_from_inventory` | `(inventory: dict, src_dir: str, *, entity_page_cache: dict[tuple[str, str], str] \| None = None, entity_occurrence_page_cache: dict[tuple[str, str, int], str] \| None = None, module_page_map: dict[str, str] \| None = None, surfaces: Mapping[str, Mapping] \| None = None, generation_inputs: Mapping[str, object] \| None = None, previous_manifest: SyncManifest \| None = None, retained_page_paths: Iterable[str] \| None = None, unknown_evidence_reason: str = EVIDENCE_NOT_RECORDED, source_content_hashes: Mapping[str, str] \| None = None) -> 'SyncManifest'` | — | — |
| `_normalize_md` | `(text: str) -> str` | — | — |
| `_write_md_if_changed` | `(path: Path, text: str) -> str` | — | Write markdown only when content changes. |
| `_section_bounds` | `(lines: list[str], heading: str) -> tuple[int, int, int] \| None` | — | Return ``(heading_index, body_start, body_end)`` for a level-2 heading. |
| `_trim_blank_lines` | `(lines: list[str]) -> list[str]` | — | — |
| `_section_body` | `(markdown: str, heading: str) -> str \| None` | — | — |
| `_replace_section_body` | `(markdown: str, heading: str, body: str) -> str` | — | — |
| `_preserve_level_two_section_exact` | `(existing: str, generated: str, heading: str) -> str` | — | Splice a human-owned level-two section without normalizing its body. |
| `_is_placeholder_description` | `(value: str \| None) -> bool` | — | — |
| `_should_preserve_semantic_value` | `(existing: str \| None, generated: str \| None, old_generated: str \| None) -> bool` | — | — |
| `_split_table_row` | `(line: str) -> list[str]` | — | — |
| `_format_table_row` | `(cells: list[str]) -> str` | — | — |
| `_is_table_separator` | `(cells: list[str]) -> bool` | — | — |
| `_semantic_table_key` | `(cell: str) -> str` | — | — |
| `_table_description_cells` | `(markdown: str, heading: str) -> dict[str, str]` | — | — |
| `_preserve_table_description_cells` | `(markdown: str, heading: str, descriptions: dict[str, str], old_descriptions: Mapping[str, str \| tuple[str, ...]] \| None = None) -> tuple[str, int]` | — | — |
| `_merge_semantic_markdown` | `(existing: str, generated: str, table_headings: tuple[str, ...], *, old_description: str \| None = None, old_table_descriptions: dict[str, dict[str, str]] \| None = None) -> SemanticMergeResult` | — | Preserve human-written semantic fields in regenerated wiki markdown. |
| `_written_by_syncs` | `(existing: str, old_semantics: Mapping \| None, others: Iterable[Mapping]) -> Mapping \| None` | — | Return all texts that a sync can have written on a page, first those that it shows. |
| `_merge_entity_semantics` | `(existing: str, generated: str, old_semantics: Mapping \| None = None, *, docstring: str \| None = None, others: Iterable[Mapping] = ()) -> SemanticMergeResult` | — | Keep what a person has written on an entity page. |
| `_merge_module_semantics` | `(existing: str, generated: str, old_semantics: Mapping \| None = None, *, docstring: str \| None = None, others: Iterable[Mapping] = ()) -> SemanticMergeResult` | — | Keep what a person has written on a module page. |
| `_governance_moves_for_sync` | `(diff: SyncDiff, manifest: SyncManifest, *, entity_page_cache: Mapping[tuple[str, str], str], page_transitions: PageTransitionPlan \| None = None, ledger: GovernanceLedger \| None = None) -> dict[str, str]` | — | Carry identity from the executed plan, or a compatibility diff. |
| `_affected_source_files` | `(diff: SyncDiff) -> set[str]` | — | — |
| `_source_guards` | `(diff: SyncDiff, manifest: SyncManifest, *, applicable: bool = True)` | — | — |
| `_infrastructure_guards` | `(plan: InfrastructureSyncPlan, *, applicable: bool = True)` | — | — |
| `_size_message` | `(checks: Iterable[SyncGuard], *, created: int = 0, removed: int = 0) -> str \| None` | — | Render the first CLI diagnostic without dropping any reasons from the plan. |
| `_large_diff_message` | `(diff: SyncDiff, manifest: SyncManifest) -> str \| None` | — | — |
| `_large_infrastructure_message` | `(plan: InfrastructureSyncPlan) -> str \| None` | — | — |
| `_record_page_write_state` | `(result: SyncResult \| None, state: str) -> None` | — | Fold one deterministic Markdown write state into command page counters. |
| `_collision_maps` | `(inventory: dict, src_dir: str) -> tuple[set[str], set[str], dict[tuple[str, str], str]]` | — | Return (colliding_stems, colliding_cls, entity_page_name_cache). |
| `_empty_generated_section_context` | `() -> '_GeneratedSectionContext'` | — | — |
| `_has_existing_module_dependency_sections` | `(wiki_dir: Path) -> bool` | — | — |
| `_fallback_dependency_analysis` | `(options: '_SyncRunOptions', inventory: dict, source_snapshot: SourceSnapshot \| None) -> dict` | — | — |
| `_build_generated_section_context` | `(options: '_SyncRunOptions', inventory: dict, *, call_edges: list[dict] \| None = None, dependency_analysis: dict \| None = None, source_snapshot: SourceSnapshot \| None = None, restore_module_dependencies: bool = False) -> '_GeneratedSectionContext'` | — | — |
| `_target_entities_for_diff` | `(diff: SyncDiff, inventory: dict) -> set[tuple[str, str]]` | — | — |
| `_relationships_for_targets` | `(inventory: dict, module_page_map: dict[str, str], target_entities: set[tuple[str, str]]) -> dict` | — | — |
| `_refresh_files_for_diff` | `(diff: SyncDiff) -> list[str]` | — | — |
| `_file_entity_page_map` | `(filepath: str, file_data: dict, entity_page_cache: dict[tuple[str, str], str], entity_occurrence_page_cache: dict[tuple[str, str, int], str] \| None = None) -> dict[str, str]` | — | — |
| `_read_transition_page` | `(ctx: _ApplyDiffContext, path: Path) -> str \| None` | — | — |
| `_write_transition_page` | `(ctx: _ApplyDiffContext, path: Path, text: str) -> str` | — | — |
| `_returned_unchanged` | `(ctx: _ApplyDiffContext, owner: ManifestPageSource, path: str \| None) -> bool` | — | Whether the file of a former page is back with the content that the page describes. |
| `_rows_of_returned_page` | `(ctx: _ApplyDiffContext, item: PageTransition \| None) -> WrittenTexts \| None` | — | Tell which rows of a former page can go when its file is back. |
| `_previous_file_semantics` | `(ctx: _ApplyDiffContext, owner: ManifestPageSource, path: str \| None) -> Mapping` | — | Return the texts that the last sync of a file has generated. |
| `_texts_of_merged_branches` | `(ctx: _ApplyDiffContext, path: Path) -> Iterable[Mapping]` | — | Return what merged branches have generated for the class or module of a page. |
| `_previous_module_semantics` | `(ctx: _ApplyDiffContext, path: Path) -> Mapping \| None` | — | — |
| `_previous_entity_semantics` | `(ctx: _ApplyDiffContext, path: Path) -> dict \| None` | — | — |
| `_record_page_write` | `(result: SyncResult, page_kind: str, page_name: str, write_state: str, *, metadata_only: bool) -> None` | — | — |
| `_merge_revived_source_page` | `(ctx, path, existing, generated, kind, docstring)` | — | — |
| `_keep_own_sections` | `(ctx: _ApplyDiffContext, existing: str, merge_result: SemanticMergeResult, *recorded: Mapping \| None) -> SemanticMergeResult` | — | Keep the sections that somebody has added to the page of a class or module that was gone. |
| `_merge_entity_page` | `(ctx: _ApplyDiffContext, entity_path: Path, generated: str, result: SyncResult, docstring: str \| None) -> SemanticMergeResult` | — | — |
| `_merge_module_page` | `(ctx: _ApplyDiffContext, module_path: Path, generated: str, result: SyncResult, docstring: str \| None) -> SemanticMergeResult` | — | — |
| `_apply_entity_page` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult, filepath: str, cls: dict, mod_page_name: str, entity_page_name: str) -> None` | — | — |
| `_render_sync_module` | `(filepath, file_data, file_entity_page_map, module_pages, occurrences, dependencies, src_dir, selection_configured, include_plugins)` | — | — |
| `_apply_module_page` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult, filepath: str, file_data: dict, mod_page_name: str, file_entity_page_map: dict[str, str]) -> None` | — | — |
| `_apply_refreshed_file_pages` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult, refresh_files: list[str], *, only_pages: frozenset[str] \| None = None) -> None` | — | — |
| `_record_unchanged_file_skips` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult, refresh_files: list[str]) -> None` | — | — |
| `_deprecate_existing_page` | `(path: Path, result: SyncResult, page_kind: str, page_name: str, *, execution: PageTransitionExecution \| None = None) -> None` | — | — |
| `_departed_pages` | `(ctx: _ApplyDiffContext, filepath: str, old_info: Mapping[str, object], sources: Mapping[str, str]) -> list[str]` | — | Return the pages that a removed file leaves behind, by the names they have now. |
| `_deprecate_removed_files` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult) -> None` | — | — |
| `_removed_source_info_from_mappings` | `(manifest: SyncManifest, source_path: str) -> dict` | — | Recover page coordinates for a repair-pending removed source. |
| `_replace_generated_section` | `(existing: str, generated: str, heading: str) -> str` | — | — |
| `_record_generated_section_write` | `(result: SyncResult, diff: SyncDiff, filepath: str, page_kind: str, section_label: str, page_name: str) -> None` | — | — |
| `_refresh_entity_relationship_sections` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult) -> None` | — | — |
| `_refresh_module_dependency_sections` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult) -> None` | — | — |
| `_refresh_generated_sections` | `(ctx: _ApplyDiffContext, diff: SyncDiff, result: SyncResult) -> None` | — | — |
| `_apply_diff_page_maps` | `(inventory: dict, src_dir: str, entity_page_cache: dict[tuple[str, str], str] \| None, entity_occurrence_page_cache: dict[tuple[str, str, int], str] \| None, module_page_map: dict[str, str] \| None) -> tuple[dict[tuple[str, str], str], dict[tuple[str, str, int], str], dict[str, str]]` | — | — |
| `_build_apply_diff_context` | `(*, wiki_dir: Path, src_dir: str, inventory: dict, manifest: SyncManifest, entity_page_cache: dict[tuple[str, str], str], entity_occurrence_page_cache: dict[tuple[str, str, int], str], module_page_map: dict[str, str], relationships: dict, generated_sections: _GeneratedSectionContext \| None, diff: SyncDiff, preserve_semantic: bool, include_plugins: bool, source_selection_policy: SourceSelectionPolicy \| None, released_inputs: ReleasedPageInputs \| None = None, source_content_hashes: Mapping[str, str] \| None = None) -> _ApplyDiffContext` | — | — |
| `_apply_planned_diff` | `(ctx, diff, result, refresh_files, execution = None, *, refresh_unchanged_sections = True) -> None` | — | — |
| `_apply_diff` | `(diff: SyncDiff, wiki_dir: Path, inventory: dict, src_dir: str, manifest: SyncManifest, *, entity_page_cache: dict[tuple[str, str], str] \| None = None, entity_occurrence_page_cache: dict[tuple[str, str, int], str] \| None = None, module_page_map: dict[str, str] \| None = None, generated_sections: _GeneratedSectionContext \| None = None, preserve_semantic: bool = True, include_plugins: bool = True, source_selection_policy: SourceSelectionPolicy \| None = None, transition_execution: PageTransitionExecution \| None = None, refresh_unchanged_sections: bool = True, source_content_hashes: Mapping[str, str] \| None = None) -> SyncResult` | — | Regenerate pages for new/changed files, deprecate pages for removed files. |
| `_removed_entity_page_name` | `(wiki_dir: Path, cls_name: str, filepath: str, old_info: dict) -> Optional[str]` | — | Resolve the existing entity page for a class whose source file was removed. |
| `_removed_entity_page_names` | `(wiki_dir: Path, filepath: str, old_info: Mapping[str, object]) -> list[str]` | — | Return every page of a removed file's classes, including repeated ones. |
| `_selection_pruning_has_changes` | `(prepared: _PreparedSyncRun) -> bool` | — | — |
| `_applied_sync_has_changes` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun, result: SyncResult) -> bool` | — | Return whether this command mode actually changed public wiki state. |
| `_updated_surface_policies` | `(options: _SyncRunOptions, manifest: 'SyncManifest') -> tuple[dict[str, dict], bool]` | — | — |
| `_surface_policy` | `(surfaces: Mapping[str, Mapping], key: str) -> Mapping \| None` | — | — |
| `_filtered_surface_inventory` | `(inventory: dict, *, exclude_tests: bool) -> dict` | — | — |
| `_flow_plan` | `(options: _SyncRunOptions, surfaces: Mapping[str, Mapping], entry_points: list[dict], *, allow_legacy_creation: bool) -> tuple[tuple[dict, ...], tuple[dict, ...], int]` | — | — |
| `_dependency_plan` | `(options: _SyncRunOptions, surfaces: Mapping[str, Mapping], inventory: dict, *, source_snapshot: SourceSnapshot \| None = None, cached_analysis: dict \| None = None) -> tuple[dict, dict \| None, tuple[str, ...], tuple[str, ...], int]` | — | — |
| `_build_surface_initialization_plan` | `(options: _SyncRunOptions, manifest: 'SyncManifest', inventory: dict, entry_points: list[dict], *, source_changed: bool, api_contracts: dict \| None, generation_inputs: Mapping[str, object], source_snapshot: SourceSnapshot \| None = None, cached_dependency_analysis: dict \| None = None) -> _SurfaceInitializationPlan` | — | — |
| `_surface_guards` | `(plan: _SurfaceInitializationPlan, wiki_dir: Path, removed: int, *, applicable: bool = True)` | — | — |
| `_large_surface_message` | `(plan: _SurfaceInitializationPlan, wiki_dir: Path, *, removed_pages: int = 0) -> str \| None` | — | — |
| `_unverified_owner` | `(plan: SyncGuardPlan) -> SyncGuardPlan` | — | — |
| `_record_guard_plan` | `(options: _SyncRunOptions, plan: SyncGuardPlan) -> SyncGuardPlan` | — | Keep the checkout decision when a preview adds its source and page observations. |
| `_sync_guard_plan` | `(options: _SyncRunOptions, prepared: _GuardInputs, *, surfaces_planned: bool = True) -> SyncGuardPlan` | — | Classify the effective application diff before either staging or writing. |
| `_print_dry_run_plan` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> bool` | — | — |
| `_surface_args` | `(value: object) -> frozenset[str]` | — | — |
| `_flow_category_args` | `(value: object) -> frozenset[str] \| None` | — | — |
| `_manifest_openapi_path` | `(manifest: 'SyncManifest') -> str \| None` | — | Return the persisted OpenAPI path, rejecting malformed v4 state. |
| `_resolve_openapi_generation_input` | `(options: _SyncRunOptions, manifest: 'SyncManifest', source_snapshot: SourceSnapshot) -> tuple[str \| None, dict[str, object]]` | — | Validate OpenAPI state before inventory/cache writes and update metadata. |
| `_linked_api_contracts` | `(contracts: Mapping[str, object], entry_points: Iterable[Mapping[str, object]]) -> dict` | — | Attach stable flow ids to operations with statically linked handlers. |
| `sync_request_from_args` | `(args) -> SyncRequest` | — | Translate an argparse-compatible namespace into a typed sync request. |
| `_sync_run_options_from_args` | `(args) -> _SyncRunOptions` | — | — |
| `_job_request` | `(request: SyncRequest) -> ExtractionJobRequest` | — | — |
| `_sync_run_options_from_request` | `(request: SyncRequest) -> _SyncRunOptions` | — | — |
| `_load_or_seed_manifest` | `(options: _SyncRunOptions) -> tuple[Optional['SyncManifest'], bool]` | — | — |
| `_validate_persisted_source_selection` | `(options: _SyncRunOptions, manifest: SyncManifest \| None) -> None` | — | — |
| `_extract_current_inventory` | `(options: _SyncRunOptions, *, source_snapshot: SourceSnapshot \| None = None, implementation_cache_artifacts = None) -> _ExtractedSyncInventory` | — | — |
| `_qualify_surviving_module_inventory` | `(options, snapshot, manifest, result, *, observations = None)` | — | Resolve prior-owned sparse paths through attributable parser observations. |
| `_prepare_sync_page_maps` | `(inventory: dict) -> _SyncPageMaps` | `@observed_phase('page_maps')` | — |
| `_compute_sync_diff` | `(manifest: 'SyncManifest', inventory: dict, options: _SyncRunOptions, page_maps: _SyncPageMaps, source_content_hashes: Mapping[str, str]) -> 'SyncDiff'` | — | — |
| `_generator_refresh_diff` | `(diff: 'SyncDiff', inventory: Mapping[str, Mapping]) -> 'SyncDiff'` | — | Return an apply-only diff that regenerates every live managed concept page. |
| `_mark_pending_repair_sources_changed` | `(manifest: SyncManifest, inventory: Mapping[str, Mapping], diff: 'SyncDiff') -> None` | — | Force one trusted regeneration for recoverable unknown evidence. |
| `_recoverable_evidence_refresh_sources` | `(manifest: SyncManifest, inventory: Mapping[str, Mapping], diff: SyncDiff) -> tuple[str, ...]` | — | Select unchanged sources whose captured invalid basis now normalizes. |
| `_guard_display_value` | `(value: str) -> str` | — | Keep untrusted paths/producer labels bounded and escape terminal controls. |
| `_sync_guard_detail_lines` | `(diff: SyncDiff, application_diff: SyncDiff, infrastructure_plan: InfrastructureSyncPlan, *, generator_refresh_required: bool, prior_generator_version: str \| None, evidence_refresh_sources: tuple[str, ...] = (), source_selection_prune: SourceSelectionPruneResult \| None = None, infrastructure_deferred: bool = False, complete_paths: bool = False) -> list[str]` | — | Explain the already computed plan; this does not reclassify or approve it. |
| `_guard_path_sample_lines` | `(kind: str, reasons: Mapping[str, str], *, limit: int \| None = _GUARD_PATH_SAMPLE_LIMIT) -> list[str]` | — | — |
| `_sync_preview_argv` | `(options: _SyncRunOptions) -> list[str]` | — | Retain the caller's planning bindings without granting write approval. |
| `_sync_preview_hint` | `(options: _SyncRunOptions) -> str` | — | — |
| `_exit_if_large_unforced_diff` | `(options: _SyncRunOptions, diff: 'SyncDiff', manifest: 'SyncManifest', inventory_result: InventoryResult, infrastructure_plan: InfrastructureSyncPlan, *, include_infrastructure: bool = True, source_diff: SyncDiff \| None = None, generator_refresh_required: bool = False, prior_generator_version: str \| None = None, evidence_refresh_sources: tuple[str, ...] = (), source_selection_prune: SourceSelectionPruneResult \| None = None, checks: Iterable[SyncGuard] \| None = None) -> None` | — | — |
| `_apply_sync_changes` | `(options: _SyncRunOptions, manifest: 'SyncManifest', inventory: dict, diff: 'SyncDiff', page_maps: _SyncPageMaps, surface_plan: _SurfaceInitializationPlan, graph_observations: _RuntimeGraphObservations, infrastructure_plan: InfrastructureSyncPlan, source_snapshot: SourceSnapshot, source_selection_prune: SourceSelectionPruneResult, *, apply_infrastructure: bool = True, transition_execution: PageTransitionExecution \| None = None, refresh_unchanged_sections: bool = True) -> 'SyncResult'` | `@observed_phase('page_application')` | — |
| `_apply_source_selection_prune` | `(wiki_dir: Path, prune: SourceSelectionPruneResult, page_maps: _SyncPageMaps, result: SyncResult) -> None` | — | — |
| `_workflow_link_updates` | `(wiki_dir: Path, moves: dict[str, str]) -> list[tuple[Path, str]]` | — | Rewrite only parsed workflow destinations. Keep ambiguous references for review. |
| `_planned_workflow_moves` | `(wiki_dir: Path, workflows: dict, pages: list, committed_state: CommittedKnowledgeState \| None, merged_pages: Mapping[str, str]) -> tuple[dict[str, str], frozenset[str]]` | — | Return renamed pages, and pages whose name another function takes over. |
| `_planned_generated_surface_prune` | `(wiki_dir: Path, source_snapshot: SourceSnapshot, inventory: Mapping[str, Mapping], graph_observations: _RuntimeGraphObservations, *, defer_detector_retirement: bool = False, migrate_workflows: bool = False, committed_state: CommittedKnowledgeState \| None = None, merged_pages: Mapping[str, str] \| None = None) -> _GeneratedSurfaceTransition` | — | Prove managed live workflows and generated pages absent from the live set. |
| `_has_only_generated_sections` | `(kind: PageKind, markdown: str) -> bool` | — | — |
| `_generated_surface_pages_without_index` | `(wiki_dir: Path) -> tuple[str, ...]` | — | Return recognizable generated flow/workflow pages lacking ownership state. |
| `_apply_surface_page_changes` | `(options: _SyncRunOptions, inventory: dict, page_maps: _SyncPageMaps, surface_plan: _SurfaceInitializationPlan, *, graph_observations: _RuntimeGraphObservations \| None = None, source_snapshot: SourceSnapshot \| None = None, result: SyncResult \| None = None) -> None` | — | — |
| `_detect_sync_entry_points` | `(inventory: dict, src_dir: str, *, source_snapshot: SourceSnapshot \| None = None, include_plugins: bool = True) -> _SyncEntryPointAnalysis` | — | — |
| `_selected_sync_flow_entries` | `(options: _SyncRunOptions, surface_plan: _SurfaceInitializationPlan) -> list[dict]` | — | — |
| `_canonical_sync_surface_flow_targets` | `(options: _SyncRunOptions, entry_points: list[dict], surface_plan: _SurfaceInitializationPlan) -> list[dict]` | — | Select detected metadata for extant and about-to-be-created flow pages. |
| `_canonical_surface_flow_entries` | `(inventory: Mapping[str, Mapping], entry_points: list[dict], rendering_flows: list[dict], rendering_data_flows: list[dict]) -> list[dict]` | — | Project sync observations into bootstrap's canonical flow metadata. |
| `_build_sync_graph_observations` | `(options: _SyncRunOptions, inventory: dict, source_snapshot: SourceSnapshot, entry_points: list[dict], entrypoint_observations: dict, surface_plan: _SurfaceInitializationPlan, dependency_analysis: dict \| None, *, data_effect_observations: Mapping \| None = None, import_observations: Mapping \| None = None) -> _RuntimeGraphObservations` | `@observed_phase('graph_observations')` | — |
| `_print_sync_summary` | `(result: 'SyncResult', diff: 'SyncDiff', infrastructure_plan: InfrastructureSyncPlan \| None = None) -> None` | — | — |
| `_print_surface_summary` | `(plan: _SurfaceInitializationPlan) -> None` | — | — |
| `_discover_infrastructure_plan` | `(source_snapshot: SourceSnapshot, generation_inputs: Mapping[str, object]) -> InfrastructureSyncPlan` | — | — |
| `_with_planned_infrastructure_state` | `(plan: _SurfaceInitializationPlan, infrastructure_plan: InfrastructureSyncPlan) -> _SurfaceInitializationPlan` | — | — |
| `_with_planned_infrastructure_deselection_state` | `(plan: _SurfaceInitializationPlan, infrastructure_plan: InfrastructureSyncPlan) -> _SurfaceInitializationPlan` | — | — |
| `_sync_reuse_input_basis` | `(options: _SyncRunOptions, manifest: SyncManifest, inventory_result: InventoryResult, source_snapshot: SourceSnapshot, surface_plan: _SurfaceInitializationPlan, repository_evidence: RepositoryEvidence, observation_inputs_hash: str \| None = None) -> dict[str, object] \| None` | — | — |
| `_sync_repository_evidence` | `(options, source_snapshot, committed_state)` | — | — |
| `_try_sync_knowledge_reuse` | `(options: _SyncRunOptions, manifest: SyncManifest, inventory_result: InventoryResult, source_snapshot: SourceSnapshot, surface_plan: _SurfaceInitializationPlan, repository_evidence: RepositoryEvidence, committed_state: CommittedKnowledgeState, observation_inputs_hash: str \| None = None) -> _ReusedSync \| None` | `@observed_phase('knowledge_reuse')` | — |
| `_preflight_page_transition_governance` | `(wiki_dir: Path, plan: PageTransitionPlan) -> None` | — | — |
| `_plan_source_page_transitions` | `(wiki_dir: Path, manifest: SyncManifest, inventory: dict, diff: SyncDiff, module_page_map: Mapping[str, str], entity_occurrence_page_map: Mapping[tuple[str, str, int], str], *, source_selection_policy: SourceSelectionPolicy \| None = None, released_inputs: ReleasedPageInputs \| None = None, source_content_hashes: Mapping[str, str] \| None = None) -> PageTransitionPlan` | — | — |
| `_with_merged_pages` | `(options, manifest, inventory, maps, source_content_hashes, committed_state, leaving) -> SyncManifest` | — | Know the pages that a merged branch has brought. This sync removes the ``leaving`` ones. |
| `_prepare_sync_run` | `(options: _SyncRunOptions, *, captured: InventoryResult \| None = None) -> _PreparedSyncRun \| _ReusedSync \| None` | — | — |
| `_preflight_sync_governance` | `(wiki_dir: Path, manifest: SyncManifest, *, committed_state: CommittedKnowledgeState \| None = None) -> None` | — | Reject corrupt or missing committed governance before page mutation. |
| `_infrastructure_page_path` | `(wiki_dir: Path, record: Mapping[str, object]) -> Path` | — | — |
| `_merge_infrastructure_notes` | `(existing: str \| None, generated: str) -> str` | — | — |
| `_record_infrastructure_write` | `(result: SyncResult, state: str, *, label: str) -> None` | — | — |
| `_write_current_infrastructure_page` | `(options: _SyncRunOptions, plan: InfrastructureSyncPlan, result: SyncResult, source_path: str, *, module_page_map: Mapping[str, str], unsupported_sources: Mapping[str, Mapping[str, object]], semantic_source: Path \| None = None) -> Path` | — | — |
| `_qualify_infrastructure_page_drift` | `(options: _SyncRunOptions, plan: InfrastructureSyncPlan, *, page_maps: _SyncPageMaps, source_snapshot: SourceSnapshot) -> InfrastructureSyncPlan` | — | Promote page drift without treating the semantic Notes body as generated. |
| `_apply_infrastructure_plan` | `(options: _SyncRunOptions, plan: InfrastructureSyncPlan, result: SyncResult, *, page_maps: _SyncPageMaps, source_snapshot: SourceSnapshot) -> None` | — | — |
| `_apply_deselected_infrastructure_pages` | `(options: _SyncRunOptions, plan: InfrastructureSyncPlan, result: SyncResult) -> None` | — | — |
| `_apply_current_infrastructure_plan` | `(options: _SyncRunOptions, plan: InfrastructureSyncPlan, result: SyncResult, *, page_maps: _SyncPageMaps, source_snapshot: SourceSnapshot) -> None` | — | — |
| `_apply_prepared_sync` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> SyncResult` | — | — |
| `_rebuild_module_hashes` | `(options, prepared)` | — | Re-establish renderer evidence from live sources during an explicit knowledge rebuild. |
| `_finalize_prepared_sync` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun, result: SyncResult, *, target_wiki_dir: Path \| None = None, dry_run: bool = False) -> KnowledgeCommitResult` | — | — |
| `_print_selection_prune_summary` | `(prepared: _PreparedSyncRun) -> None` | — | — |
| `_print_sync_artifact_actions` | `(result: KnowledgeCommitResult) -> None` | — | — |
| `_run_sync_dry_run` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> None` | — | — |
| `_simulate_sync_dry_run` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun, *, capture_projection: Callable[[SyncProjection], None] \| None = None, visit_staged: Callable[[Path], None] \| None = None, capture_artifacts: Callable[[KnowledgeCommitResult], None] \| None = None, scratch_parent: Path \| None = None) -> SyncResult` | — | Optionally expose source expectations and actual pages from a successful preview. |
| `_live_page_error` | `(exc: MarkdownEncodingError, staged_wiki: Path, live_wiki: Path) -> MarkdownEncodingError` | — | Name the user's page, not its copy in the discarded preview directory. |
| `_staged_write_basis` | `(staged_wiki: Path, *, adopted: bool)` | `@contextmanager` | Give a dry run's staged copy the write basis a writing sync would have. |
| `_unsafe_dry_run_symlink` | `(wiki_dir: Path) -> str \| None` | — | Return the first symlink that would escape an isolated preview tree. |
| `_enforce_sync_write_safety` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> None` | — | Require write authorization before a prepared sync can mutate the wiki. |
| `_execute_prepared_sync` | `(options, prepared, *, target_wiki_dir = None, dry_run = False, capture_artifacts = None) -> SyncResult` | — | — |
| `_preflight_delivery` | `(target: Path, delivery: GitDelivery \| None, *, proposal = None) -> None` | — | Check proposed bytes, or the committed snapshot on an explicit no-op handoff. |
| `_preflight_on_staged_copy` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> None` | — | Run the dry run exactly as a standalone one would, before any live write. |
| `_run_prepared_sync` | `(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> None` | — | — |
| `run` | `(args) -> None` | — | CLI entry point: sync from argparse options, exiting like the command. |
| `_failed_guard_plan` | `(plan: SyncGuardPlan \| None, exc: BaseException) -> SyncGuardPlan` | — | Keep earlier observations on failure. Never infer a clean plan from a stop. |
| `execute_sync` | `(request: SyncRequest, *, delivery: GitDelivery \| None = None) -> SyncOutcome` | — | Run one sync without argparse or process exits. |
| `_exit_code` | `(exc: SystemExit) -> int` | — | — |
| `run_request` | `(request: SyncRequest, *, delivery: GitDelivery \| None = None) -> None` | — | Run one sync for a command: output goes to the host, stops raise SyncAborted. |
| `_refuse_open_conflicts` | `(options: _SyncRunOptions, commits: WikiCommits, wiki: list[str]) -> None` | — | Say what to do first if a merge is not finished. ``wiki`` are pages of the wiki with conflict marks. |
| `_finish_merge` | `(options: _SyncRunOptions, commits: WikiCommits, conflicts: list[str]) -> tuple[Layout, tuple[str, ...]]` | — | Give the wiki what both sides of a merge have, so that this sync can combine it. |
| `_tell_dropped_texts` | `(commits: WikiCommits, layout: Layout, is_preview: bool = False) -> None` | — | Say which texts of the branches are not in the wiki, because somebody has chosen others. Nothing else tells about them later. |
| `_verify_written_wiki` | `(request: SyncRequest, options: _SyncRunOptions) -> None` | — | Run the strict checks once on the wiki this sync just wrote. |
| `_run_sync_options` | `(options, write_basis = None) -> None` | — | — |
| `_preserve_index_custom_sections` | `(old_md: str, new_md: str) -> str` | — | — |
| `_overlay_live_index_metadata` | `(existing: list[dict], live: Iterable[Mapping], *, key: str) -> list[dict]` | — | Retain existing page coverage while preferring canonical live metadata. |
| `_sync_workflow_index_entries` | `(wiki_dir: Path, inventory: dict) -> list[dict]` | — | — |
| `_sync_flow_index_entries` | `(wiki_dir: Path, graph_observations: _RuntimeGraphObservations, *, source_overrides: Mapping[str, str] \| None = None) -> list[dict]` | — | — |
| `_retained_initialization_source_overrides` | `(options: _SyncRunOptions, plan: _SurfaceInitializationPlan) -> dict[str, str]` | — | Keep prior generated ownership for surfaces deferred by initialization. |
| `_initialization_flow_entries` | `(options: _SyncRunOptions, graph_observations: _RuntimeGraphObservations, plan: _SurfaceInitializationPlan) -> list[dict]` | — | Retain prior rich flow metadata unless flow initialization replaces it. |
| `_sync_infrastructure_index_entries` | `(wiki_dir: Path, plan: InfrastructureSyncPlan) -> list[dict]` | — | — |
| `_initialization_infrastructure_index_entries` | `(wiki_dir: Path, plan: InfrastructureSyncPlan) -> list[dict]` | — | Retain the persisted infrastructure metadata while source work is deferred. |
| `_rebuild_index` | `(wiki_dir: Path, inventory: dict, src_dir: str, *, entity_page_cache: dict[tuple[str, str], str] \| None = None, entity_occurrence_page_cache: dict[tuple[str, str, int], str] \| None = None, module_page_map: dict[str, str] \| None = None, preserve_semantic: bool = True, workflow_entries: list[dict] \| None = None, flow_entries: list[dict] \| None = None, infra_entries: list[dict] \| None = None, retired_entity_pages: list[str] \| None = None, previous_history: Mapping \| None = None, file_history: Mapping \| None = None) -> str` | — | Regenerate index.md from the live inventory. |
| `_rebuild_surface_only_index` | `(wiki_dir: Path, manifest: SyncManifest, *, preserve_semantic: bool = True, workflow_entries: list[dict] \| None = None, flow_entries: list[dict] \| None = None, infra_entries: list[dict] \| None = None, log_present: bool \| None = None) -> str` | — | Re-index only pages already present during source-deferred backfill. |
| `_list_existing_pages` | `(directory: Path, extra_key: str) -> list[dict]` | — | Return a list of ``{"name": stem}`` dicts for every .md file in *directory*. |
| `_markdown_title` | `(path: Path) -> str` | — | — |
| `_list_existing_architecture_pages` | `(wiki_dir: Path) -> list[dict]` | — | Return ``{"name", "page"}`` entries for architecture pages present on disk. |
| `_generated_page_entry` | `(path: Path) -> str` | — | Return a generated flow/workflow entry point without interpreting prose. |
| `_generated_page_code_field` | `(path: Path, label: str) -> str` | — | Return one exact backtick-delimited generated metadata field. |
| `_list_existing_workflow_pages` | `(directory: Path) -> list[dict]` | — | Return disk-backed workflow metadata used by source-deferred indexing. |
| `_list_existing_infrastructure_pages` | `(directory: Path) -> list[dict]` | — | Return disk-backed infrastructure metadata during source deferral. |
| `_list_existing_flow_pages` | `(directory: Path, *, source_overrides: Mapping[str, str] \| None = None) -> list[dict]` | — | Return disk-backed flow metadata for generated index reconstruction. |
| `_preserve_flow_behavior` | `(old_md: str, new_md: str) -> str` | — | Carry a human-edited ``## Behavior`` section into regenerated flow md. |
| `_api_operations_for_flow` | `(contracts: Mapping[str, object] \| None, entry_point: Mapping[str, object]) -> list[dict]` | — | — |
| `_regenerate_workflow_pages` | `(options: _SyncRunOptions, inventory: dict, module_page_map: dict[str, str], *, workflows_enabled: bool, managed_page_paths: frozenset[str], new_page_paths: frozenset[str], moves: tuple[tuple[str, str], ...] = (), result: SyncResult \| None = None) -> int` | — | Refresh proven generated workflows and create explicitly planned pages. |
| `_regenerate_flow_pages` | `(options: _SyncRunOptions, inventory: dict, module_page_map: dict[str, str], *, entry_points: list[dict] \| None = None, allow_create: bool = False, api_contracts: Mapping[str, object] \| None = None, data_flow_enabled: bool = True, call_edges: list[dict] \| None = None, evaluated_flows: list[dict] \| None = None, evaluated_data_flows: list[dict] \| None = None, source_snapshot: SourceSnapshot \| None = None, managed_page_paths: frozenset[str] = frozenset(), new_page_paths: frozenset[str] = frozenset(), result: SyncResult \| None = None) -> int` | — | Regenerate flow pages from the current inventory, preserving Behavior. |
| `_regenerate_api_contracts_page` | `(options: _SyncRunOptions, page_maps: _SyncPageMaps, plan: _SurfaceInitializationPlan, *, result: SyncResult \| None = None) -> int` | — | Regenerate the canonical mixed API surface while preserving Notes. |
| `_preserve_notes` | `(old_md: str, new_md: str) -> str` | — | Carry a human-edited ``## Notes`` section into regenerated architecture md. |
| `_regenerate_dependency_pages` | `(options: _SyncRunOptions, inventory: dict, module_page_map: dict[str, str], *, dependency_analysis: dict \| None = None, source_snapshot: SourceSnapshot \| None = None, target_pages: Iterable[str] \| None = None, detail: str = 'auto', result: SyncResult \| None = None) -> int` | — | Regenerate dependencies.md / load-order.md, preserving ``## Notes``. |
| `_append_log` | `(wiki_dir: Path, src_dir: str, diff: SyncDiff, result: SyncResult, *, log_date: str, source_snapshot: SourceSnapshot, generation_inputs: Mapping[str, object], plugin_lock_path: str \| None, plugin_lock_hash: str \| None, surface_plan: _SurfaceInitializationPlan \| None = None, infrastructure_plan: InfrastructureSyncPlan \| None = None, source_selection_prune: SourceSelectionPruneResult \| None = None, source_changes_applied: bool = True, infrastructure_changes_applied: bool = True) -> None` | — | — |
